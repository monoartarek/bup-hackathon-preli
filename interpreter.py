import os
import json
import re
from dotenv import load_dotenv

load_dotenv()


def _to24(h, ap):
    if ap == "pm" and h != 12:
        return h + 12
    if ap == "am" and h == 12:
        return 0
    return h


def _norm_ampm(text):
    t = text.lower()
    t = t.replace("a.m.", "am").replace("p.m.", "pm")
    t = t.replace("a.m", "am").replace("p.m", "pm")
    return t


def _parse_side(h_str, ap_str, word_str):
    if word_str:
        w = word_str.lower()
        if w == "noon":
            return 12, "pm"
        if w == "midnight":
            return 0, "am"
    return int(h_str), (ap_str.lower() if ap_str else None)


TIME_RE = re.compile(
    r"(?:from|between)?\s*"
    r"(?:(?P<h1>\d{1,2})(?::\d{2})?\s*(?P<ap1>am|pm)?|(?P<w1>noon|midnight))"
    r"\s*(?:to|until|till|through|thru|and|-|–|—)\s*"
    r"(?:(?P<h2>\d{1,2})(?::\d{2})?\s*(?P<ap2>am|pm)?|(?P<w2>noon|midnight))",
    re.IGNORECASE,
)


def _hours_from_text(text):
    t = _norm_ampm(text)
    m = TIME_RE.search(t)
    if not m:
        return []
    h1, ap1 = _parse_side(m.group("h1"), m.group("ap1"), m.group("w1"))
    h2, ap2 = _parse_side(m.group("h2"), m.group("ap2"), m.group("w2"))
    if ap1 and not ap2:
        ap2 = ap1
    if ap2 and not ap1:
        ap1 = ap2
    h1_24 = _to24(h1, ap1)
    h2_24 = _to24(h2, ap2)
    if h2_24 <= h1_24:
        h2_24 += 24
    return list(range(h1_24, h2_24))


def _fallback_interpret(notes, battery_capacity=None):
    out = []
    for i, note in enumerate(notes):
        n = note.lower()
        hours = _hours_from_text(note)

        # --- solar_reduction ---
        if any(w in n for w in ["solar", "pv", "panel"]) and \
           any(w in n for w in ["reduc", "drop", "half", "%", "output"]):
            factor = None
            if "half" in n:
                factor = 0.5
            else:
                pm = re.search(r"(\d{1,3})\s*%", n)
                if pm:
                    pct = float(pm.group(1))
                    if "reduc" in n or "drop by" in n:
                        factor = 1.0 - pct / 100.0
                    else:
                        factor = pct / 100.0
            if factor is not None:
                out.append({
                    "note_index": i, "applies": True,
                    "directive_type": "solar_reduction",
                    "structured_adjustment": {
                        "hours": hours, "factor": round(factor, 6)
                    },
                    "explanation": "Solar reduced during window.",
                })
                continue

        # --- no_discharge / no_charge (discharge FIRST) ---
        is_discharge = "discharg" in n
        is_charge = ("charg" in n) and not is_discharge
        negative = any(w in n for w in [
            "not", "no ", "disabl", "unavail", "isolat", "off",
            "protect", "without", "must not", "do not"
        ])

        if is_discharge and negative:
            out.append({
                "note_index": i, "applies": True,
                "directive_type": "no_discharge_window",
                "structured_adjustment": {"hours": hours},
                "explanation": "No discharging during window.",
            })
            continue

        if is_charge and negative:
            out.append({
                "note_index": i, "applies": True,
                "directive_type": "no_charge_window",
                "structured_adjustment": {"hours": hours},
                "explanation": "No charging during window.",
            })
            continue

        # --- max_grid_window ---
        if "grid" in n and any(w in n for w in [
                "exceed", "limit", "cap", "at or below", "maximum",
                "not more than"]):
            km = re.search(r"(\d+(?:\.\d+)?)\s*kwh", n)
            if km:
                out.append({
                    "note_index": i, "applies": True,
                    "directive_type": "max_grid_window",
                    "structured_adjustment": {
                        "hours": hours,
                        "max_grid_kwh": float(km.group(1)),
                    },
                    "explanation": "Grid cap during window.",
                })
                continue

        # --- minimum_battery_reserve ---
        if "battery" in n and any(w in n for w in [
                "reserve", "at least", "remain", "keep", "emergency"]):
            km = re.search(r"(\d+(?:\.\d+)?)\s*kwh", n)
            if km:
                val = float(km.group(1))
            else:
                pm = re.search(r"(\d{1,3})\s*%", n)
                if pm:
                    pct = float(pm.group(1))
                    if battery_capacity:
                        val = pct / 100.0 * battery_capacity
                    else:
                        val = pct
                else:
                    val = 0.0
            if val > 0:
                out.append({
                    "note_index": i, "applies": True,
                    "directive_type": "minimum_battery_reserve",
                    "structured_adjustment": {
                        "hours": hours,
                        "minimum_energy_kwh": round(val, 4),
                    },
                    "explanation": "Reserve requirement.",
                })
                continue

        # --- no_op ---
        out.append({
            "note_index": i, "applies": False,
            "directive_type": "no_op",
            "structured_adjustment": None,
            "explanation": "Not related to energy schedule.",
        })
    return out


def interpret_notes(notes, battery_capacity=None):
    key = os.getenv("OPENAI_API_KEY", "")
    if not key or key.startswith("sk-placeholder"):
        print("[interpreter] using rule-based fallback")
        return _fallback_interpret(notes, battery_capacity)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=key)
        resp = client.chat.completions.create(
            model=os.getenv("MODEL_NAME", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": (
                    "Return ONLY JSON array. Each item: "
                    '{"note_index": int, "applies": bool, '
                    '"directive_type": str, "structured_adjustment": dict|null, '
                    '"explanation": str}. Types: solar_reduction, '
                    "minimum_battery_reserve, no_charge_window, "
                    "no_discharge_window, max_grid_window, no_op."
                )},
                {"role": "user", "content": "\n".join(
                    f"{i}. {n}" for i, n in enumerate(notes))}
            ],
            response_format={"type": "json_object"},
            temperature=0,
            timeout=8,
        )
        data = json.loads(resp.choices[0].message.content)
        if isinstance(data, list):
            return data
        for k in ("directives", "directive_interpretation", "results"):
            if k in data:
                return data[k]
        return _fallback_interpret(notes, battery_capacity)
    except Exception as e:
        print(f"[interpreter] LLM failed: {e}, using fallback")
        return _fallback_interpret(notes, battery_capacity)
