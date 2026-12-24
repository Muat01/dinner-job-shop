"""Aggregate results/menus.csv into results/summary.json (every number quoted in the README)."""
import json
from pathlib import Path
import pandas as pd
R = Path(__file__).parent / "results"
d = pd.read_csv(R / "menus.csv")
b = d[d.kitchen == "baseline"]
w = b.pivot(index="menu", columns="method", values="window_min"); c = b.pivot(index="menu", columns="method", values="cold_min")
x = b.pivot(index="menu", columns="method", values="worst_wait_min")
n = b[b.method == "optimal"].set_index("menu").dishes
s = {"menus": len(w), "solved": d[d.method == "optimal"].status.value_counts().to_dict(),
     "window": w.mean().round(1).to_dict(), "cold": c.mean().round(1).to_dict(), "worst_wait": x.mean().round(1).to_dict(),
     "window_by_size": {m: w[m].groupby(n).mean().round(1).to_dict() for m in w}, "cold_by_size": {m: c[m].groupby(n).mean().round(1).to_dict() for m in w}}
s["vs_longest_first"] = {"already_optimal_window_pct": round(100 * float((w.longest_first == w.optimal).mean()), 1),
    "mean_saving_min": round(float((w.longest_first - w.optimal).mean()), 1), "max_saving_min": int((w.longest_first - w.optimal).max()),
    "saves_10_plus_pct": round(100 * float((w.longest_first - w.optimal >= 10).mean()), 1)}
s["vs_count_back"] = {"already_optimal_window_pct": round(100 * float((w.count_back == w.optimal).mean()), 1),
    "mean_saving_min": round(float((w.count_back - w.optimal).mean()), 1), "max_saving_min": int((w.count_back - w.optimal).max()),
    "saves_10_plus_pct": round(100 * float((w.count_back - w.optimal >= 10).mean()), 1)}
s["all_hot_within_10_min_pct"] = (100 * (x <= 10).mean()).round(1).to_dict()
o = d[d.method == "optimal"].pivot(index="menu", columns="kitchen", values="window_min")
s["kitchen_change_min"] = o.sub(o.baseline, axis=0).mean().round(1).to_dict()
s["kitchen_helps_pct"] = (100 * o.lt(o.baseline, axis=0).mean()).round(1).to_dict()
s["kitchen_hurts_pct"] = (100 * o.gt(o.baseline, axis=0).mean()).round(1).to_dict()
s["kitchen_change_by_size"] = {k: (o[k] - o.baseline).groupby(n).mean().round(1).to_dict() for k in o}
t = pd.read_csv(R / "on_time.csv")
s["feast_on_time"] = {m: {"p_at_0": float(g[g.headstart_min == 0].p_on_time.iloc[0]), "p_at_5": float(g[g.headstart_min == 5].p_on_time.iloc[0]), "p_at_10": float(g[g.headstart_min == 10].p_on_time.iloc[0]),
    "headstart_for_90": int(g[g.p_on_time >= .9].headstart_min.min()), "mean_late": float(g.mean_late.iloc[0]), "mean_cold": float(g.mean_cold.iloc[0])} for m, g in t.groupby("method")}
(R / "summary.json").write_text(json.dumps(s, indent=1)); print(json.dumps(s, indent=0))
