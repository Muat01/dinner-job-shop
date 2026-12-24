"""The dinner problem: tasks, kitchen, scoring and an independent feasibility checker."""
from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path

RECIPES = json.loads((Path(__file__).parent / "recipes.json").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Kitchen:
    cooks: int = 1
    burners: int = 2
    shelves: int = 2      # oven trays that fit at once; they must share a temperature


@dataclass(frozen=True)
class Task:
    key: str
    dish: str
    dur: int
    hands: int
    burner: int
    oven: int
    temp: int | None
    after: tuple
    nowait: bool          # must start the minute its (single) predecessor ends


def build(menu) -> dict[str, Task]:
    if len(set(menu)) != len(menu):
        raise ValueError("each dish can appear once")
    tasks = {}
    for d in menu:
        for s in RECIPES[d]["steps"]:
            k = f"{d}.{s['id']}"
            tasks[k] = Task(k, d, s["dur"], s["hands"], s["burner"], s["oven"], s["temp"],
                            tuple(f"{d}.{a}" for a in s["after"]), s["nowait"])
    return tasks


def evaluate(tasks, start) -> dict:
    """window = first step to serving. cold = minutes hot dishes wait on the counter, summed."""
    t0 = min(start.values())
    serve = max(start[k] + t.dur for k, t in tasks.items())
    ready = {}
    for k, t in tasks.items():
        ready[t.dish] = max(ready.get(t.dish, 0), start[k] + t.dur)
    waits = {d: serve - r for d, r in ready.items() if RECIPES[d]["hot"]}
    return dict(window=serve - t0, cold=sum(waits.values()), worst=max(waits.values(), default=0), waits=waits)


def check(tasks, start, kitchen) -> list[str]:
    """Minute-by-minute check that shares no code with the solvers. Empty list = feasible."""
    err = []
    for k, t in tasks.items():
        for a in t.after:
            gap = start[k] - (start[a] + tasks[a].dur)
            if gap < 0:
                err.append(f"{k} starts before {a} ends")
            if t.nowait and gap != 0:
                err.append(f"{k} must follow {a} immediately")
    lo, hi = min(start.values()), max(start[k] + t.dur for k, t in tasks.items())
    for m in range(lo, hi):
        on = [t for k, t in tasks.items() if start[k] <= m < start[k] + t.dur]
        if sum(t.hands for t in on) > kitchen.cooks:
            err.append(f"minute {m}: too many hands")
        if sum(t.burner for t in on) > kitchen.burners:
            err.append(f"minute {m}: too many burners")
        oven = [t.temp for t in on if t.oven]
        if len(oven) > kitchen.shelves:
            err.append(f"minute {m}: oven full")
        if len(set(oven)) > 1:
            err.append(f"minute {m}: two oven temperatures")
    return err


def assign_lanes(tasks, start, attr) -> dict[str, int]:
    """Give each task that uses a resource a concrete unit (cook 0, burner 1, ...)."""
    free, lane = [], {}
    for k in sorted((k for k in tasks if getattr(tasks[k], attr)), key=lambda k: start[k]):
        for i, f in enumerate(free):
            if f <= start[k]:
                break
        else:
            free.append(0); i = len(free) - 1
        free[i] = start[k] + tasks[k].dur
        lane[k] = i
    return lane
