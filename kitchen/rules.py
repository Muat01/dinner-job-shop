"""How people cook without a solver. All three respect every kitchen constraint."""
from .model import build


def _blocks(tasks):
    """Merge no-wait chains into rigid blocks: list of [(key, offset), ...]."""
    head, off = {}, {}
    for k, t in tasks.items():                       # recipes list predecessors first
        if t.nowait:
            a = t.after[0]
            head[k], off[k] = head[a], off[a] + tasks[a].dur
        else:
            head[k], off[k] = k, 0
    blocks = {}
    for k in tasks:
        blocks.setdefault(head[k], []).append((k, off[k]))
    return blocks


def _fits(tasks, block, s, use, kitchen):
    for k, o in block:
        t = tasks[k]
        for m in range(s + o, s + o + t.dur):
            h, b, v, temp = use.get(m, (0, 0, 0, None))
            if (h + t.hands > kitchen.cooks or b + t.burner > kitchen.burners
                    or v + t.oven > kitchen.shelves or (t.oven and v and temp != t.temp)):
                return False
    return True


def _book(tasks, block, s, use, start):
    for k, o in block:
        t = tasks[k]
        start[k] = s + o
        for m in range(s + o, s + o + t.dur):
            h, b, v, temp = use.get(m, (0, 0, 0, None))
            use[m] = (h + t.hands, b + t.burner, v + t.oven, t.temp if t.oven else temp)


def _forward(tasks, order, kitchen, release=lambda dish, start: 0):
    """Serial schedule generation: take blocks in the given order, place each as early as it fits."""
    blocks, use, start = _blocks(tasks), {}, {}
    for d in order:
        base = release(d, start)
        for h, block in blocks.items():
            if tasks[h].dish != d:
                continue
            s = max([base] + [start[a] + tasks[a].dur for a in tasks[h].after])
            while not _fits(tasks, block, s, use, kitchen):
                s += 1
            _book(tasks, block, s, use, start)
    return start


def one_at_a_time(menu, kitchen):
    """Finish a recipe completely, then open the next one."""
    tasks = build(menu)
    return _forward(tasks, menu, kitchen,
                    lambda d, start: max((start[k] + tasks[k].dur for k in start), default=0))


def all_at_once(menu, kitchen):
    """Start everything as early as possible, in the order the menu was written."""
    return _forward(build(menu), menu, kitchen)


def _length(dish_tasks):
    end = {}
    for k, t in dish_tasks.items():
        end[k] = max([end[a] for a in t.after], default=0) + t.dur
    return max(end.values())


def longest_first(menu, kitchen):
    """The experienced cook's rule: the dish that takes longest goes first."""
    return _forward(build(menu), sorted(menu, key=lambda d: -_length(build([d]))), kitchen)


def count_back(menu, kitchen):
    """The careful cook's rule: longest dish first, but every step as late as dinner time allows."""
    tasks = build(menu)
    blocks, use, start = _blocks(tasks), {}, {}
    succ = {h: [] for h in blocks}                    # block -> [(offset end of pred, successor head)]
    where = {k: (h, o) for h, b in blocks.items() for k, o in b}
    for k, t in tasks.items():
        if not t.nowait:
            for a in t.after:
                h, o = where[a]
                succ[h].append((o + tasks[a].dur, k))
    for d in sorted(menu, key=lambda d: -_length(build([d]))):
        for h in reversed([h for h in blocks if tasks[h].dish == d]):
            length = max(o + tasks[k].dur for k, o in blocks[h])
            s = min([-length] + [start[k] - o for o, k in succ[h]])
            while not _fits(tasks, blocks[h], s, use, kitchen):
                s -= 1
            _book(tasks, blocks[h], s, use, start)
    t0 = min(start.values())
    return {k: s - t0 for k, s in start.items()}
