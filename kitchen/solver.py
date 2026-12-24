"""Exact model in OR-Tools CP-SAT: shortest cooking window first, then the hottest food."""
from ortools.sat.python import cp_model
from .model import build, RECIPES
from .rules import longest_first


def solve(menu, kitchen, time_limit=30, workers=8, seed=1):
    tasks = build(menu)
    H = sum(t.dur for t in tasks.values())
    m = cp_model.CpModel()
    S, I = {}, {}
    for k, t in tasks.items():
        S[k] = m.new_int_var(0, H, k)
        I[k] = m.new_fixed_size_interval_var(S[k], t.dur, k)
    for k, t in tasks.items():
        for a in t.after:
            if t.nowait:
                m.add(S[k] == S[a] + tasks[a].dur)
            else:
                m.add(S[k] >= S[a] + tasks[a].dur)
    for attr, cap in (("hands", kitchen.cooks), ("burner", kitchen.burners), ("oven", kitchen.shelves)):
        ks = [k for k in tasks if getattr(tasks[k], attr)]
        m.add_cumulative([I[k] for k in ks], [1] * len(ks), cap)
    ov = [k for k in tasks if tasks[k].oven]
    for i, a in enumerate(ov):                       # different temperatures cannot share the oven
        for b in ov[i + 1:]:
            if tasks[a].temp != tasks[b].temp:
                m.add_no_overlap([I[a], I[b]])
    serve = m.new_int_var(0, H, "serve")
    waits = []
    for d in menu:
        ready = m.new_int_var(0, H, f"ready_{d}")
        m.add_max_equality(ready, [S[k] + t.dur for k, t in tasks.items() if t.dish == d])
        m.add(ready <= serve)
        if RECIPES[d]["hot"]:
            waits.append(serve - ready)
    big = H * (len(menu) + 1)                         # lexicographic: window dominates
    m.minimize(big * serve + sum(waits))
    for k, s in longest_first(menu, kitchen).items():
        m.add_hint(S[k], s)
    sv = cp_model.CpSolver()
    sv.parameters.max_time_in_seconds = time_limit
    sv.parameters.num_workers = workers
    sv.parameters.random_seed = seed
    st = sv.solve(m)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(sv.status_name(st))
    start = {k: sv.value(S[k]) for k in tasks}
    return start, dict(status=sv.status_name(st), seconds=sv.wall_time)
