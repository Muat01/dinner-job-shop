import itertools, json, random
from pathlib import Path
import pytest
from kitchen import *

ROOT = Path(__file__).resolve().parents[1]
FEAST = ["saltah", "roast_chicken", "spiced_rice", "flatbread", "sahawiq"]
RULES = [one_at_a_time, all_at_once, longest_first, count_back]
MENUS = [random.Random(i).sample(list(RECIPES), 3 + i % 3) for i in range(8)]


def test_recipes_are_well_formed():
    for d, r in RECIPES.items():
        seen = set()
        for s in r["steps"]:
            assert s["dur"] > 0 and set(s["after"]) <= seen, (d, s["id"])
            assert not s["nowait"] or len(s["after"]) == 1
            assert (s["temp"] is not None) == bool(s["oven"])
            assert set(s["name"]) == {"en", "ar", "id"} and all(s["name"].values())
            seen.add(s["id"])


@pytest.mark.parametrize("menu", MENUS)
@pytest.mark.parametrize("K", [Kitchen(), Kitchen(burners=1, shelves=1), Kitchen(cooks=2, burners=3)])
def test_every_plan_is_feasible_and_solver_is_never_worse(menu, K):
    T = build(menu)
    s, info = solve(menu, K, workers=1)
    assert info["status"] == "OPTIMAL" and check(T, s, K) == []
    best = evaluate(T, s)
    for f in RULES:
        p = f(menu, K)
        assert check(T, p, K) == [], f.__name__
        e = evaluate(T, p)
        assert (best["window"], best["cold"]) <= (e["window"], e["cold"])


def test_feast_headline():
    K, T = Kitchen(), build(FEAST)
    s, _ = solve(FEAST, K, workers=1)
    assert (evaluate(T, s)["window"], evaluate(T, s)["cold"]) == (83, 0)
    assert [evaluate(T, f(FEAST, K))["window"] for f in RULES] == [268, 137, 92, 90]


def test_solver_matches_brute_force_on_a_tiny_menu():
    menu, K = ["tempeh", "nasi_goreng"], Kitchen(burners=1)
    T, keys = build(menu), None
    keys, best = list(T), None
    for st in itertools.product(range(0, 31), repeat=3):       # slice=a, chop=b, fry rice=c; fry tempeh swept
        a, b, c = st
        if min(st) != 0:
            continue
        for f in range(a + 15, a + 40):
            p = dict(zip(keys, (a, a + 5, f, b, c)))
            if best and evaluate(T, p)["window"] > best[0]:
                continue
            if not check(T, p, K):
                e = evaluate(T, p); v = (e["window"], e["cold"])
                best = v if best is None or v < best else best
    s, _ = solve(menu, K, workers=1)
    e = evaluate(T, s)
    assert (e["window"], e["cold"]) == best


def test_checker_catches_each_kind_of_error():
    K, T = Kitchen(), build(FEAST)
    good, _ = solve(FEAST, K, workers=1)
    assert any("too many hands" in x for x in check(T, good | {"sahawiq.blend": good["flatbread.knead"]}, K))
    assert any("immediately" in x for x in check(T, good | {"spiced_rice.steam": good["spiced_rice.steam"] + 1}, K))
    assert any("two oven temperatures" in x for x in check(T, good | {"flatbread.bake": good["roast_chicken.roast"]}, K))
    assert any("before" in x for x in check(T, good | {"saltah.brown": 0}, K))
    assert any("burners" in x for x in check(T, good, Kitchen(burners=1)))
    assert any("oven full" in x for x in check(build(["wedges", "roast_chicken"]),
               {"wedges.cut": 10, "wedges.bake": 20, "roast_chicken.season": 0, "roast_chicken.roast": 10, "roast_chicken.rest": 70}, Kitchen(shelves=1)))


def test_simulation_without_noise_lands_on_the_plan():
    K = Kitchen()
    s, _ = solve(FEAST, K, workers=1)
    late, cold = simulate(FEAST, s, K, runs=5, cv_hands=0, cv_passive=0)
    assert late.max() < 1e-9 and cold.max() < 1e-9


def test_duplicate_dish_is_rejected():
    with pytest.raises(ValueError):
        build(["salad", "salad"])


def test_web_page_is_built_from_current_sources():
    page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    for f in ("kitchen/recipes.json", "web/engine.js", "web/src/app.js", "web/src/style.css"):
        assert (ROOT / f).read_text(encoding="utf-8") in page, f"run web/build.py ({f})"
