"""README figures from results/. Colours: MH Emerald & Gold."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from kitchen import RECIPES, build, assign_lanes
from experiments import FEAST
R, D = Path("results"), Path("docs")
BG, INK, SOFT, GRID, MUT = "#131A17", "#EEF2EF", "#B7C2BC", "#24302A", "#7E8C85"
EM, GOLD, CH = "#22C98A", "#E6B94A", ["#16A673", "#4F86E0", "#B88A26", "#D05A74", "#9479E6"]
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 13, "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": GRID, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "ytick.major.size": 0, "axes.titlelocation": "left", "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlepad": 14})
s = json.loads((R / "summary.json").read_text())
N = {"optimal": "Optimised", "count_back": "Count back from dinner", "longest_first": "Longest dish first", "all_at_once": "Start everything at once", "one_at_a_time": "One dish at a time"}

fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True, layout="constrained")
for a, k, tt in zip(ax, ("window", "cold"), ("Minutes from first step to serving", "Minutes hot dishes wait, summed")):
    v = [s[k][m] for m in N]
    a.barh(list(N.values()), v, height=.5, color=[EM] + [MUT] * 4); a.invert_yaxis() if k == "window" else None
    for i, x in enumerate(v): a.text(x + max(v) * .015, i, f"{x:.0f}", va="center", fontweight="bold")
    a.set_title(tt); a.set_xticks([]); a.spines["bottom"].set_visible(False); a.set_xlim(0, max(v) * 1.1)
fig.savefig(D / "methods.png", dpi=150); plt.close()

fig, a = plt.subplots(figsize=(11, 4), layout="constrained")
o = ["second cook", "third burner", "one oven shelf only", "one burner only"]; v = [s["kitchen_change_min"][k] for k in o]
a.barh([k.capitalize() for k in o], v, height=.5, color=[EM if x < 0 else GOLD for x in v]); a.invert_yaxis(); a.axvline(0, color=SOFT, lw=1)
for i, x in enumerate(v): a.text(x + (.12 if x > 0 else -.12), i, f"{x:+.1f} min".replace("-", "−"), va="center", ha="left" if x > 0 else "right", fontweight="bold")
a.set_xlim(-8, 6); a.set_xticks([]); a.spines["bottom"].set_visible(False); a.set_title("Change in optimal cooking window, average over 3,367 menus")
fig.savefig(D / "upgrades.png", dpi=150); plt.close()

t = pd.read_csv(R / "on_time.csv"); g = t[t.method == "optimal"]; h = s["feast_on_time"]["optimal"]["headstart_for_90"]
fig, a = plt.subplots(figsize=(11, 4.4), layout="constrained"); g = g[g.headstart_min <= 20]
a.plot(g.headstart_min, 100 * g.p_on_time, color=EM, lw=2.5); y = 100 * float(g[g.headstart_min == h].p_on_time.iloc[0])
a.plot([h], [y], "o", ms=9, color=GOLD); a.annotate(f"Start {h} min early: {y:.0f}% on time", (h, y), (h + .5, y - 13), fontweight="bold")
a.grid(axis="y", color=GRID); a.set_axisbelow(True); a.set_xlabel("Head start (minutes)"); a.set_ylabel("Dinner on time (%)"); a.set_ylim(0, 103); a.set_xlim(0, 20); a.set_xticks(range(0, 21, 5))
a.set_title(f"A perfect plan is almost always late. Eleven minutes of slack gets it to {y:.0f}%." if h == 11 else "Chance that dinner is on time")
fig.savefig(D / "on_time.png", dpi=150); plt.close()

P, T = json.loads((R / "feast_plans.json").read_text()), build(FEAST)
fig, axs = plt.subplots(2, 1, figsize=(14, 8.4), sharex=True, layout="constrained")
for a, m in zip(axs, ("one_at_a_time", "optimal")):
    S = P[m]; end = max(S[k] + t.dur for k, t in T.items())
    rows = [("Hands", "hands", 0), ("Burner 1", "burner", 0), ("Burner 2", "burner", 1), ("Oven", "oven", 0)]
    for y, (_, at, u) in enumerate(rows):
        for k, l in assign_lanes(T, S, at).items():
            if l == u: a.barh(y, T[k].dur - .6, left=S[k], height=.68, color=CH[FEAST.index(T[k].dish)], alpha=1 if T[k].hands else .5)
    a.set_yticks(range(4), [r[0] for r in rows]); a.invert_yaxis(); a.axvline(end, color=GOLD, lw=2)
    a.text(end - 2 if m != "optimal" else end + 2, -.72, f"served at minute {end}", color=GOLD, fontweight="bold", ha="right" if m != "optimal" else "left")
    a.set_title(N[m])
axs[1].set_xlabel("Minutes after the first step")
fig.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in CH], [RECIPES[d]["name"]["en"] for d in FEAST], loc="outside lower center", ncol=5, frameon=False)
fig.savefig(D / "feast.png", dpi=150); plt.close()
