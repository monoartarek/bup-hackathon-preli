ALLOWED = {"solar_reduction","minimum_battery_reserve",
           "no_charge_window","no_discharge_window",
           "max_grid_window","no_op"}

def validate_directives(raw_list, notes):
    if len(raw_list) != len(notes):
        raise ValueError("Missing directive entries")
    out = []
    for i, d in enumerate(raw_list):
        dtype = d.get("directive_type")
        if dtype not in ALLOWED:
            raise ValueError(f"Bad directive_type {dtype}")
        applies = bool(d.get("applies"))
        adj = d.get("structured_adjustment")
        if dtype == "no_op":
            if applies or adj is not None:
                raise ValueError("no_op must have applies=false, adj=null")
        else:
            if not applies:
                raise ValueError("Non-no_op must have applies=true")
            hours = adj.get("hours", [])
            if hours != sorted(set(hours)) or any(h<0 or h>23 for h in hours):
                raise ValueError("Bad hours")
        out.append({**d, "note_index": i})
    return out
