"""Real kitchens are late. Replay a plan with random step times and see when dinner lands."""
import numpy as np
from .model import build, RECIPES


def simulate(menu, start, kitchen, runs=5000, cv_hands=0.25, cv_passive=0.05, seed=7):
    """Steps keep the planned order and never start before their planned minute.
    Returns minutes late (dinner - plan) and total cold minutes, one value per run."""
    tasks = build(menu)
    rng = np.random.default_rng(seed)
    order = sorted(tasks, key=lambda k: (start[k], -tasks[k].dur))
    plan_end = max(start[k] + t.dur for k, t in tasks.items())
    n = len(order)
    cv = np.array([cv_hands if tasks[k].hands else cv_passive for k in order])
    sg = np.sqrt(np.log1p(cv ** 2))
    mult = np.exp(rng.normal(size=(runs, n)) * sg - sg ** 2 / 2)      # lognormal, mean 1
    late, cold = np.empty(runs), np.empty(runs)
    for r in range(runs):
        end, cooks, burners = {}, [0.0] * kitchen.cooks, [0.0] * kitchen.burners
        oven = []                                                     # (end, temp)
        ready = {}
        for j, k in enumerate(order):
            t = tasks[k]
            s = max([float(start[k])] + [end[a] for a in t.after])
            if t.hands:
                s = max(s, min(cooks))
            if t.burner:
                s = max(s, min(burners))
            if t.oven:
                s = max([s] + [e for e, tmp in oven if tmp != t.temp])
                same = sorted(e for e, tmp in oven if tmp == t.temp and e > s)
                if len(same) >= kitchen.shelves:
                    s = same[-kitchen.shelves]
            e = s + t.dur * mult[r, j]
            end[k] = e
            if t.hands:
                cooks[cooks.index(min(cooks))] = e
            if t.burner:
                burners[burners.index(min(burners))] = e
            if t.oven:
                oven.append((e, t.temp))
            ready[t.dish] = max(ready.get(t.dish, 0.0), e)
        serve = max(max(ready.values()), plan_end)
        late[r] = serve - plan_end
        cold[r] = sum(serve - v for d, v in ready.items() if RECIPES[d]["hot"])
    return late, cold
