import json
import requests


def check_interpretation(got, expected):
    """Compare directive_interpretation lists."""
    g = got.get("directive_interpretation", [])
    e = expected.get("directive_interpretation", [])
    if len(g) != len(e):
        return False
    for gi, ei in zip(g, e):
        if gi["note_index"] != ei["note_index"]:
            return False
        if gi["applies"] != ei["applies"]:
            return False
        if gi["directive_type"] != ei["directive_type"]:
            return False
        gs = gi.get("structured_adjustment")
        es = ei.get("structured_adjustment")
        if (gs is None) != (es is None):
            return False
        if gs is not None:
            if gs.get("hours") != es.get("hours"):
                return False
            for key in es:
                if key == "hours":
                    continue
                if abs(float(gs.get(key, 0)) - float(es[key])) > 0.01:
                    return False
    return True


# Load sample cases
with open("samples/sample_cases.json") as f:
    data = json.load(f)

cases = data["cases"]
passed = 0
failed = 0

for case in cases:
    case_id = case["id"]
    inp = case["input"]
    expected = case["expected_output"]

    try:
        r = requests.post(
            "http://localhost:8000/optimize-energy",
            json=inp,
            timeout=30
        )
    except Exception as e:
        print(f"[{case_id}] REQUEST FAILED: {e}")
        failed += 1
        continue

    if r.status_code != 200:
        print(f"[{case_id}] HTTP {r.status_code}: {r.text[:200]}")
        failed += 1
        continue

    got = r.json()

    interp_ok = check_interpretation(got, expected)
    cost_ok = abs(got["total_cost_bdt"] - expected["total_cost_bdt"]) <= 0.01
    grid_ok = abs(got["total_grid_kwh"] - expected["total_grid_kwh"]) <= 0.01

    if interp_ok and cost_ok and grid_ok:
        print(f"[{case_id}] PASS  cost={got['total_cost_bdt']:.2f}")
        passed += 1
    else:
        print(f"[{case_id}] FAIL")
        if not interp_ok:
            print("   got interp:     ", got["directive_interpretation"])
            print("   expected interp:", expected["directive_interpretation"])
        if not cost_ok:
            print(f"   cost got={got['total_cost_bdt']} expected={expected['total_cost_bdt']}")
        if not grid_ok:
            print(f"   grid got={got['total_grid_kwh']} expected={expected['total_grid_kwh']}")
        failed += 1

print(f"\nPassed: {passed} / {len(cases)}")
print(f"Failed: {failed} / {len(cases)}")
