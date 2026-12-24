"""docs/dinner-job-shop.mp4 and .gif: one kitchen, two plans, one clock. Needs cairocffi and ffmpeg."""
import json, subprocess, sys
import cairocffi as C
from kitchen import RECIPES, build, assign_lanes
from experiments import FEAST
W, H, FPS, DUR = 1920, 1080, 30, 25.0
s = json.load(open("results/summary.json")); P = json.load(open("results/feast_plans.json")); T = build(FEAST)
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
BG, INK, SOFT, MUT, LINE, CARD, EM, GOLD = map(rgb, "#0B100E #EEF2EF #B7C2BC #8E9C95 #24302A #131A17 #22C98A #E6B94A".split())
CH = [rgb(c) for c in ("#16A673", "#4F86E0", "#B88A26", "#D05A74", "#9479E6")]
sf = C.ImageSurface(C.FORMAT_RGB24, W, H); c = C.Context(sf)
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3

def text(x, y, t, size, col=INK, a=1, bold=False, al="l"):
    c.select_font_face("Inter", C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD if bold else C.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    w = c.text_extents(t)[4]; c.move_to(x - (w if al == "r" else w / 2 if al == "c" else 0), y); c.set_source_rgba(*col, a); c.show_text(t); return w

def box(x, y, w, h, r, col, a=1):
    r = min(r, w / 2, h / 2)
    if w <= 0: return
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -1.5708, 0); c.arc(x + w - r, y + h - r, r, 0, 1.5708)
    c.arc(x + r, y + h - r, r, 1.5708, 3.1416); c.arc(x + r, y + r, r, 3.1416, 4.7124); c.close_path(); c.set_source_rgba(*col, a); c.fill()

ROWS = [("Hands", "hands", 0), ("Burner 1", "burner", 0), ("Burner 2", "burner", 1), ("Oven", "oven", 0)]
LANES = {m: [[k for k, l in assign_lanes(T, P[m], at).items() if l == u] for _, at, u in ROWS] for m in P}
END = {m: max(P[m][k] + t.dur for k, t in T.items()) for m in P}
X0, X1 = 240, 1820; SC = (X1 - X0) / END["one_at_a_time"]

def board(m, title, y, now, a):
    done = now >= END[m]
    text(X0, y, title, 38, INK, a, True)
    if done: text(X1, y, f"Served at minute {END[m]}." + (" Everything hot." if m == "optimal" else f" The stew has waited {END[m] - READY} min."), 34, EM if m == "optimal" else GOLD, a, True, "r")
    for i, (nm, _, _) in enumerate(ROWS):
        yy = y + 32 + i * 66; text(X0 - 24, yy + 37, nm, 26, SOFT, a, al="r"); box(X0, yy, X1 - X0, 54, 8, CARD, a)
        for k in LANES[m][i]:
            st = P[m][k]; w = min(now, st + T[k].dur) - st
            if w > 0: box(X0 + st * SC, yy, max(2, w * SC - 3), 54, 6, CH[FEAST.index(T[k].dish)], a * (1 if T[k].hands else .5))
    x = X0 + min(now, END[m]) * SC; c.set_source_rgba(*(GOLD if not done else MUT), a); c.rectangle(x - 1.5, y + 24, 3, 272); c.fill()

READY = max(P["one_at_a_time"][k] + t.dur for k, t in T.items() if t.dish == "saltah")

def frame(t):
    c.set_source_rgb(*BG); c.paint()
    fade = lambda a, b: min(ease((t - a) / .5), ease((b - t) / .4))
    if t < 3.4:
        a = fade(0, 3.4); text(W / 2, 500, "Your dinner is a job shop.", 104, INK, a, True, "c")
        text(W / 2, 590, "Five dishes. One cook. Two burners. One oven.", 44, SOFT, a * ease((t - .7) / .6), al="c")
    elif t < 17.6:
        a = fade(3.4, 17.6); now = max(0, (t - 4.4) / 11.6) * END["one_at_a_time"]; now = min(now, END["one_at_a_time"])
        x = X0
        for d, col in zip(FEAST, CH):
            box(x, 66, 26, 26, 5, col, a); x += 40 + text(x + 38, 89, RECIPES[d]["name"]["en"].split(" (")[0], 28, SOFT, a) + 34
        text(X1, 104, f"minute {int(now)}", 58, INK, a, True, "r")
        board("one_at_a_time", "One dish at a time", 210, now, a); board("optimal", "Optimised", 640, now, a)
        text(X0, 1010, "Solid blocks need your hands. Faded blocks run by themselves.", 26, MUT, a)
    elif t < 21.4:
        a = fade(17.6, 21.4); text(W / 2, 330, "Same food. Same kitchen.", 52, SOFT, a, al="c")
        for x, n, l, col in ((480, END["one_at_a_time"], "one dish at a time", MUT), (960, END["count_back"], "counting back by hand", INK), (1440, END["optimal"], "optimised", EM)):
            text(x, 600, str(n), 200, col, a, True, "c"); text(x, 680, l, 36, SOFT, a, al="c")
        text(W / 2, 830, "minutes from first step to dinner", 36, MUT, a, al="c")
    else:
        a = min(ease((t - 21.4) / .5), 1); k = s["kitchen_change_min"]
        text(W / 2, 400, f"Tested on all {s['menus']:,} menus.", 76, INK, a, True, "c")
        text(W / 2, 500, f"A second cook saves {-k['second cook']:.0f} minutes. A third burner saves almost nothing.", 42, SOFT, a, al="c")
        text(W / 2, 700, "github.com/Muat01/dinner-job-shop", 44, EM, a, True, "c")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for t in map(float, sys.argv[1:]): frame(t); sf.write_to_png(f"/tmp/v_{t}.png")
        sys.exit()
    p = subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p -movflags +faststart docs/dinner-job-shop.mp4".split(), stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): frame(i / FPS); sf.flush(); p.stdin.write(bytes(sf.get_data()))
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "4", "-t", "17", "-i", "docs/dinner-job-shop.mp4", "-vf", "fps=12,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none", "docs/dinner-job-shop.gif"])
