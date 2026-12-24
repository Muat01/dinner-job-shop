"""Full study on every possible menu of 3, 4 and 5 dishes (3,367 menus). Writes results/*.csv"""
import csv, itertools, json
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from kitchen import *

OUT = Path(__file__).parent / "results"
RULES = dict(one_at_a_time=one_at_a_time, all_at_once=all_at_once, longest_first=longest_first, count_back=count_back)
KITCHENS = {"baseline": Kitchen(), "second cook": Kitchen(cooks=2), "third burner": Kitchen(burners=3),
            "one burner only": Kitchen(burners=1), "one oven shelf only": Kitchen(shelves=1)}
FEAST = ["saltah", "roast_chicken", "spiced_rice", "flatbread", "sahawiq"]


def job(a):
    menu, kname = a
    K, T, rows = KITCHENS[kname], build(menu), []
    s, info = solve(menu, K, time_limit=20, workers=1)
    plans = {"optimal": s}
    if kname == "baseline":
        plans |= {n: f(menu, K) for n, f in RULES.items()}
    for n, p in plans.items():
        bad = check(T, p, K)
        assert not bad, (menu, n, bad[:3])
        e = evaluate(T, p)
        rows.append([len(menu), "+".join(menu), kname, n, e["window"], e["cold"], e["worst"],
                     info["status"] if n == "optimal" else ""])
    return rows


def main():
    menus = [list(m) for n in (3, 4, 5) for m in itertools.combinations(RECIPES, n)]
    # the order a menu is written in matters to two of the rules, so shuffle it (fixed seed)
    rng = np.random.default_rng(42)
    menus = [[m[i] for i in rng.permutation(len(m))] for m in menus]
    jobs = [(m, k) for k in KITCHENS for m in menus]
    with Pool() as p, open(OUT / "menus.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("dishes menu kitchen method window_min cold_min worst_wait_min status".split())
        for rows in p.imap(job, jobs, chunksize=20):
            w.writerows(rows)

    K, T = Kitchen(), build(FEAST)
    plans = {n: f(FEAST, K) for n, f in RULES.items()} | {"optimal": solve(FEAST, K, workers=1)[0]}
    (OUT / "feast_plans.json").write_text(json.dumps(plans, indent=1))
    with open(OUT / "on_time.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("method headstart_min p_on_time mean_late p90_late mean_cold".split())
        for n in ("longest_first", "count_back", "optimal"):
            late, cold = simulate(FEAST, plans[n], K, runs=20000)
            for b in range(0, 31):
                w.writerow([n, b, round(float((late <= b).mean()), 4), round(float(late.mean()), 2),
                            round(float(np.quantile(late, .9)), 2), round(float(cold.mean()), 2)])


if __name__ == "__main__":
    main()
