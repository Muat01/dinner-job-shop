# Dinner Job Shop

[![tests](https://github.com/Muat01/dinner-job-shop/actions/workflows/tests.yml/badge.svg)](https://github.com/Muat01/dinner-job-shop/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C98A.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org)

**Your dinner is a job shop.** The dishes are orders, the burners and oven are machines, and one pair of hands is the bottleneck. This project schedules a home kitchen with the methods used on a factory floor, so every dish reaches the table hot at the same minute.

![Five dishes, one cook, everything ready at 19:00](docs/dinner-job-shop.gif)

- **Use it tonight:** https://muat01.github.io/dinner-job-shop/ (works on a phone, in English · العربية · Bahasa Indonesia)
- **Watch the video with sound:** [docs/dinner-job-shop.mp4](docs/dinner-job-shop.mp4) (47 s). The soundtrack is the schedule: hands play the wood block, the burners play bass and hi-hat, the oven plays the chords. One dish at a time sounds lonely. The optimised plan sounds like a band.

> The recipes hold typical home-cooking times. They are estimates, not measured data and not tested recipes. Cook meat, fish and eggs until they are safe, whatever the timer says.

## The web app

Pick 2 to 5 of 14 dishes, set your cooks, burners and oven shelves, and say when dinner is. You get the time to start, a plan for each resource, and a **cook mode**: a live screen that shows what to do now, what is running by itself and what comes next. If you fall behind, one button moves the rest of the plan by five minutes.

Everything runs in the browser. There is no server and no account.

## Results

I solved **every possible menu of 3, 4 or 5 dishes: 3,367 menus** in five kitchens. CP-SAT proved all 16,835 plans optimal.

### 1. Good habits get you most of the way

![Average over all menus](docs/methods.png)

| Average over 3,367 menus | Window (min) | Waiting on the counter (dish-min) |
|---|---:|---:|
| **Optimised** | **83.0** | **17.0** |
| Count back from dinner, longest dish first | 89.4 | 35.8 |
| Longest dish first | 95.7 | 76.0 |
| Start everything at once | 112.6 | 131.8 |
| One dish at a time | 187.5 | 259.9 |

Cooking one dish at a time takes more than twice as long, but it is an easy opponent. The fair one is a careful cook who counts back from dinner time. Against that cook the optimiser saves 6.5 minutes on average and halves the time food spends cooling. It saves 10 minutes or more on 18% of menus.

**If you remember one thing:** start with the longest dish and count back from dinner. That needs no software.

### 2. Do not buy a third burner

![Changing the kitchen](docs/upgrades.png)

A third burner shortens the optimal window by 0.1 minutes on average and helps on only 3% of menus. A second cook saves 6.3 minutes and helps on 57%. The bottleneck is hands, not the stove. This is the theory of constraints in your kitchen.

### 3. A perfect plan is almost always late

![On-time probability](docs/on_time.png)

I replayed the five-dish feast 20,000 times with random step times (25% variation when hands are involved, 5% when a step runs by itself). Started exactly on schedule, dinner was on time in 0.2% of runs. **Starting 11 minutes early raised that to 92%.** The optimiser does not protect you from variation: the simpler rules need about the same head start (10 minutes).

### 4. A phone can do it

CP-SAT cannot run in a static page, so the app uses its own search: it schedules backwards from serving time and improves the order of the steps. I compared it with CP-SAT on 4,714 plans:

| Check | Result |
|---|---:|
| Same cooking window as the proven optimum | 99.2% |
| Same window and same waiting time | 97.4% |
| Largest window gap | 2 min |

## The feast

Saltah, roast chicken, spiced rice, flatbread and sahawiq, with one cook, two burners and one oven:

![Two plans for the same feast](docs/feast.png)

## The model

A resource-constrained scheduling problem with 14 recipes and 44 steps.

| Kitchen | Model |
|---|---|
| Hands, burners, oven shelves | Cumulative resources |
| "Chop before you fry" | Precedence constraints |
| "The simmer follows the fry at once" | No-wait constraints |
| Chicken at 200 °C, bread at 230 °C | Steps with different temperatures cannot share the oven |
| Short evening, hot food | Minimise the window first, then the waiting of hot dishes |

Every plan, from the solver or from a rule, passes a separate minute-by-minute checker (`kitchen/model.py`). A test also compares the solver with brute force on a small menu.

## Limitations

- **Estimated times.** Different times would change the numbers, and possibly the ranking of kitchen upgrades.
- **The oven changes temperature instantly.** Real ovens need some minutes to heat between dishes, and preheating is not a step.
- **No setup or cleaning steps**, and no count of pans or counter space.
- **The simulated cook does not adapt.** They follow the planned order even when another order would now be better. The on-time study covers one menu.
- **"Menus" means combinations of these 14 dishes.** Averages describe this recipe book, not all home cooking.

## Run it

```bash
git clone https://github.com/Muat01/dinner-job-shop.git
cd dinner-job-shop
pip install -r requirements.txt -r requirements-dev.txt

python -m pytest             # 31 tests
python experiments.py        # the full study, about a minute on 2 cores
python summary.py            # every number quoted above -> results/summary.json
python make_figures.py       # figures (uses the Inter font if installed)
python make_video.py         # video and GIF (needs ffmpeg and scipy)
node web/parity.js           # browser engine against CP-SAT, about 20 minutes
```

```python
from kitchen import Kitchen, solve, build, evaluate

menu = ["satay", "nasi_goreng", "gado_gado"]
start, info = solve(menu, Kitchen(cooks=1, burners=2))
print(info["status"], evaluate(build(menu), start))
```

**Add your own dish:** edit `web/build_data.py`, run it, then run `python web/build.py`.

## Files

```
kitchen/       recipes, model and checker, cooking rules, CP-SAT solver, simulation
experiments.py the study            summary.py  the numbers quoted here
web/           browser engine, page sources, build script, parity check
docs/          the web app (index.html), figures and video
results/       all plans as CSV and JSON
tests/         pytest suite
```

## License

MIT · Muatasem Hadi · MEng candidate in Industrial Engineering, Telkom University
