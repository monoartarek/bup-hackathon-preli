import pulp
from schemas import OptimizeResponse, HourlyPlan, DirectiveInterpretation

def solve(req, directives):
    hours = req.hours
    bat = req.battery

    eff_solar = [h.solar_kwh for h in hours]
    min_e = [bat.minimum_energy_kwh]*24
    max_c = [bat.max_charge_kwh_per_hour]*24
    max_d = [bat.max_discharge_kwh_per_hour]*24
    max_g = [None]*24

    for d in directives:
        adj = d.get("structured_adjustment") or {}
        hs = adj.get("hours", [])
        t = d["directive_type"]
        if t == "solar_reduction":
            for h in hs: eff_solar[h] *= adj["factor"]
        elif t == "minimum_battery_reserve":
            for h in hs: min_e[h] = max(min_e[h], adj["minimum_energy_kwh"])
        elif t == "no_charge_window":
            for h in hs: max_c[h] = 0
        elif t == "no_discharge_window":
            for h in hs: max_d[h] = 0
        elif t == "max_grid_window":
            for h in hs: max_g[h] = adj["max_grid_kwh"]

    prob = pulp.LpProblem("grid", pulp.LpMinimize)
    grid = [pulp.LpVariable(f"g{h}", lowBound=0) for h in range(24)]
    sol  = [pulp.LpVariable(f"s{h}", lowBound=0) for h in range(24)]
    ch   = [pulp.LpVariable(f"c{h}", lowBound=0) for h in range(24)]
    dis  = [pulp.LpVariable(f"d{h}", lowBound=0) for h in range(24)]
    E    = [pulp.LpVariable(f"E{h}", lowBound=0) for h in range(24)]
    con  = [pulp.LpVariable(f"co{h}", cat="Binary") for h in range(24)]
    don  = [pulp.LpVariable(f"do{h}", cat="Binary") for h in range(24)]

    for h in range(24):
        prob += ch[h] <= max_c[h]*con[h]
        prob += dis[h] <= max_d[h]*don[h]
        prob += con[h] + don[h] <= 1
        prob += sol[h] <= eff_solar[h]
        if max_g[h] is not None:
            prob += grid[h] <= max_g[h]
        prob += grid[h] + sol[h] + dis[h] == hours[h].demand_kwh + ch[h]
        if h == 0:
            prob += E[h] == bat.initial_energy_kwh + ch[h] - dis[h]
        else:
            prob += E[h] == E[h-1] + ch[h] - dis[h]
        prob += E[h] >= min_e[h]
        prob += E[h] <= bat.capacity_kwh

    prob += E[23] == bat.initial_energy_kwh
    prob += pulp.lpSum(grid[h]*hours[h].tariff_bdt_per_kwh for h in range(24))
    prob.solve(pulp.PULP_CBC_CMD(msg=0))

    plan = []
    for h in range(24):
        g = grid[h].varValue or 0
        s = sol[h].varValue or 0
        c = ch[h].varValue or 0
        d = dis[h].varValue or 0
        e = E[h].varValue or 0
        if c > 1e-6: act, kwh = "charge", c
        elif d > 1e-6: act, kwh = "discharge", d
        else: act, kwh = "idle", 0
        plan.append(HourlyPlan(
            hour=h, grid_kwh=round(g,4), solar_used_kwh=round(s,4),
            battery_action=act, battery_kwh=round(kwh,4),
            battery_energy_after_kwh=round(e,4)
        ))

    total_g = sum(p.grid_kwh for p in plan)
    total_c = sum(p.grid_kwh*hours[p.hour].tariff_bdt_per_kwh for p in plan)
    peak_g  = max(p.grid_kwh for p in plan)

    return OptimizeResponse(
        scenario_id=req.scenario_id,
        directive_interpretation=[DirectiveInterpretation(**d) for d in directives],
        hourly_plan=plan,
        total_grid_kwh=round(total_g,4),
        total_cost_bdt=round(total_c,4),
        peak_grid_kwh=round(peak_g,4),
        plan_summary="Valid 24-hour schedule minimizing grid cost."
    )
