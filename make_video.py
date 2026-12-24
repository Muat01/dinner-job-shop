"""docs/dinner-job-shop.mp4: the same five dishes cooked twice, drawn and scored from results/feast_plans.json.
python make_video.py            full render        python make_video.py 8 25     stills at 8 s and 25 s -> /tmp
Needs cairocffi, scipy and ffmpeg."""
import json, math, random, subprocess, sys
import cairocffi as C
from kitchen import RECIPES, build, assign_lanes
from experiments import FEAST
from video_score import score
W, H, FPS, DUR = 1920, 1080, 30, 47.0
SUM = json.load(open("results/summary.json")); P = json.load(open("results/feast_plans.json")); T = build(FEAST)
ONE, OPT = "one_at_a_time", "optimal"
END = {m: max(P[m][k] + t.dur for k, t in T.items()) for m in P}
READY = {m: {d: max(P[m][k] + t.dur for k, t in T.items() if t.dish == d) for d in FEAST} for m in P}
BL = {m: assign_lanes(T, P[m], "burner") for m in P}
A1, A2 = (4.5, 15.0), (19.0, 31.0)
START = 17 * 60 + 37
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
INK, SOFT, EM, GOLD, BAD, BG = map(rgb, "#F4F6F2 #C3D0C9 #22C98A #F0C24F #F0616D #0B100E".split())
COL = dict(zip(FEAST, map(rgb, ("#1FB57E", "#5B92F0", "#D9A22F", "#E0667F", "#A58BF0"))))
sf = C.ImageSurface(C.FORMAT_RGB24, W, H); c = C.Context(sf); TAU = math.tau
cl = lambda x, a=0., b=1.: max(a, min(b, x)); ease = lambda x: 1 - (1 - cl(x)) ** 3
back = lambda x: 1 + 2.7 * (cl(x) - 1) ** 3 + 1.7 * (cl(x) - 1) ** 2
mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
def src(col, a=1): c.set_source_rgba(*col, a)
def rr(x, y, w, h, r, col, a=1):
    if w <= 1 or h <= 1: return
    r = min(r, w / 2, h / 2); c.new_path(); c.arc(x+w-r, y+r, r, -TAU/4, 0); c.arc(x+w-r, y+h-r, r, 0, TAU/4); c.arc(x+r, y+h-r, r, TAU/4, TAU/2); c.arc(x+r, y+r, r, TAU/2, TAU*.75); c.close_path(); src(col, a); c.fill()
def el(x, y, rx, ry, col, a=1, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, TAU); c.restore(); src(col, a); c.fill()
def line(pts, w, col, a=1):
    c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_line_width(w); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); src(col, a); c.stroke()
def curve(p0, p1, p2, p3, w, col, a=1):
    c.new_path(); c.move_to(*p0); c.curve_to(*p1, *p2, *p3); c.set_line_width(w); c.set_line_cap(C.LINE_CAP_ROUND); src(col, a); c.stroke()
def text(x, y, s, size, col=INK, a=1, bold=True, al="l"):
    c.select_font_face("Inter", C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD if bold else C.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    w = c.text_extents(s)[4]; c.move_to(x - (w if al == "r" else w / 2 if al == "c" else 0), y); src(col, a); c.show_text(s); return w

def steam(x, y, t, n=3, a=.5, h=90):
    for i in range(n):
        k = (t * .55 + i / n) % 1; xx = x + (i - (n - 1) / 2) * 20
        curve((xx, y - k * h), (xx + 12 * math.sin(t * 3 + i), y - k * h - 14), (xx - 12 * math.sin(t * 3 + i), y - k * h - 28), (xx + 3, y - k * h - 40), 6, INK, a * math.sin(math.pi * k))

def dish(d, x, y, t, s=1., cold=0., hot=1.):
    """A finished dish standing on y. The crockery has the dish's colour in the timeline."""
    c.save(); c.translate(x, y); c.scale(s, s); k = COL[d]; f = lambda h: mix(rgb(h), rgb("#7E95A6"), cold * .75)
    if d in ("saltah", "sahawiq"):
        r = 52 if d == "saltah" else 36
        el(0, -34, r, 13, f("#7A4B24") if d == "saltah" else f("#D8432F")); c.new_path(); c.arc(0, -34, r, 0, TAU / 2); c.close_path(); c.save(); c.clip(); c.rectangle(-60, -34, 120, 36); src(k); c.fill(); c.restore(); rr(-20, -4, 40, 7, 3, k)
        el(0, -34, r - 5, 10, f("#8A5A2B") if d == "saltah" else f("#D8432F"))
        if d == "saltah": el(-8, -37, 26, 7, f("#CFE3A0")); el(14, -34, 12, 4, f("#E7F0C8"))
        else: [el(px, -35 + py, 4, 2.5, f("#5FBF4A")) for px, py in ((-14, 0), (4, 3), (15, -2))]
    else:
        el(0, -4, 60, 11, k); el(0, -8, 50, 8, INK)
        if d == "roast_chicken":
            el(0, -33, 40, 26, f("#C9772B")); el(-10, -42, 22, 12, f("#E39A48")); 
            for q in (-1, 1): el(q * 34, -24, 17, 10, f("#B5651D"), rot=-q * .6); line([(q * 46, -32), (q * 56, -42)], 7, f("#F1E3C8"))
        elif d == "spiced_rice":
            c.new_path(); c.move_to(-44, -10); c.curve_to(-34, -62, 34, -62, 44, -10); c.close_path(); src(f("#F2C04A")); c.fill()
            r_ = random.Random(4); [el(r_.uniform(-28, 28), r_.uniform(-36, -14), 5, 2.2, f(r_.choice(("#FFF0B8", "#B85A1E", "#FFF0B8"))), rot=r_.uniform(0, 3)) for _ in range(20)]
        else:
            for i in range(3): el(0, -14 - i * 11, 46 - i * 2, 11, f(("#D9A45C", "#E5B56E", "#EDC586")[i])); [el(px + i * 5, -16 - i * 11, 6, 2.5, f("#A86B2E")) for px in (-24, 2, 20)]
    if cold > .9:
        for i in range(4): line([(-46, -70), (-46 + 60 * math.cos(i * .42), -70 + 52 * math.sin(i * .42))], 1.6, INK, .55)
        for q in (20, 36, 50): curve((-46 + q, -70), (-46 + q * .9, -70 + q * .3), (-46 + q * .6, -70 + q * .7), (-46 + q * .35, -70 + q * .9), 1.6, INK, .55)
    c.restore()
    if hot > 0 and RECIPES[d]["hot"]: steam(x, y - 60 * s, t, 3, .55 * hot, 70 * s)

SKY = [(0, "#7FB4D6"), (60, "#F2A65A"), (95, "#C45F6B"), (140, "#2B2F5B"), (268, "#0D1230")]
def sky(m):
    for (a, x), (b, y) in zip(SKY, SKY[1:]):
        if m <= b: return mix(rgb(x), rgb(y), cl((m - a) / (b - a)))
    return rgb(SKY[-1][1])
def clockface(x, y, r, m):
    el(x, y, r + 9, r + 9, GOLD); el(x, y, r, r, INK); mm = START + m
    for i in range(12): a = i * TAU / 12; line([(x + math.sin(a) * r * .82, y - math.cos(a) * r * .82), (x + math.sin(a) * r * .92, y - math.cos(a) * r * .92)], 5, BG)
    for a, l, w in ((mm / 720 * TAU, .5, 9), (mm / 60 * TAU, .76, 6)): line([(x, y), (x + math.sin(a) * r * l, y - math.cos(a) * r * l)], w, BG)
    el(x, y, 7, 7, BAD)

HANDSTEP = {"knead": "knead", "shape": "knead", "dough": "knead", "season": "shake"}
STX = {"board": 270, 0: 625, 1: 805, "idle": 450}
class Cook: x = 450.
def cook(x, t, act, look=0):
    """act: chop knead shake stir idle cheer"""
    by = 6 * math.sin(t * 12) * (act in ("chop", "knead", "stir")); y = 590 + by * .4; skin = rgb("#C98F5F")
    rr(x - 66, y - 150, 132, 180, 50, INK); rr(x - 36, y - 120, 72, 150, 14, EM)
    el(x, y - 205, 52, 56, skin); el(x - 50, y - 200, 9, 13, skin); el(x + 50, y - 200, 9, 13, skin)
    c.new_path(); c.arc(x, y - 212, 53, TAU * .52, TAU * .98); c.close_path(); src(rgb("#231815")); c.fill()
    sw = 4 * math.sin(t * 6) * (act != "idle"); rr(x - 48, y - 262, 96, 34, 6, INK); el(x - 30 + sw, y - 282, 32, 28, INK); el(x + 30 + sw, y - 282, 32, 28, INK); el(x + sw, y - 298, 38, 34, INK); el(x + sw, y - 272, 30, 26, INK)
    ex = look * 7
    if (t % 3.1) < .12: [line([(x + q * 19 - 6, y - 208), (x + q * 19 + 6, y - 208)], 4, BG) for q in (-1, 1)]
    else: [el(x + q * 19 + ex, y - 208, 5.5, 7, BG) for q in (-1, 1)]
    curve((x - 24, y - 186), (x - 12, y - 176), (x - 4, y - 184), (x, y - 188), 7, rgb("#231815")); curve((x + 24, y - 186), (x + 12, y - 176), (x + 4, y - 184), (x, y - 188), 7, rgb("#231815"))
    if act == "cheer": el(x, y - 171, 13, 11, rgb("#5A1F1A"))
    elif act == "idle": line([(x - 9, y - 168), (x + 9, y - 168)], 4, rgb("#5A1F1A"))
    else: curve((x - 12, y - 172), (x - 5, y - 163), (x + 5, y - 163), (x + 12, y - 172), 4, rgb("#5A1F1A"))
    s1, s2 = (x - 58, y - 118), (x + 58, y - 118); arm = lambda s, m, h: (curve(s, m, m, h, 30, INK), el(*h, 17, 16, skin))
    if act == "cheer": k = 14 * math.sin(t * 14); arm(s1, (x - 110, y - 150), (x - 104, y - 265 + k)); arm(s2, (x + 110, y - 150), (x + 104, y - 265 - k))
    elif act == "idle": arm(s1, (x - 90, y - 40), (x + 26, y - 62)); arm(s2, (x + 90, y - 40), (x - 26, y - 46))
    elif act == "stir": k = t * 9; arm(s1, (x - 95, y - 60), (x - 62, y - 12)); arm(s2, (x + 80, y - 90), (x + 10 + 16 * math.cos(k), y - 98 + 5 * math.sin(k))); line([(x + 10 + 16 * math.cos(k), y - 98), (x - 2 + 20 * math.cos(k), y - 52)], 8, rgb("#B98046"))
    elif act == "knead": k = 12 * math.sin(t * 13); arm(s1, (x - 92, y - 60), (x - 26, y - 28 + k)); arm(s2, (x + 92, y - 60), (x + 26, y - 28 - k))
    elif act == "shake": k = 12 * math.sin(t * 26); arm(s1, (x - 92, y - 60), (x - 55, y - 20)); h = (x + 24, y - 92 + k); arm(s2, (x + 92, y - 96), h); rr(h[0] - 24, h[1] - 14, 24, 34, 6, GOLD); [el(h[0] - 14 + 12 * math.sin(i * 9 + t * 5), h[1] + 28 + ((t * 90 + i * 11) % 34), 2.6, 2.6, INK) for i in range(6)]
    else:
        k = abs(math.sin(t * 12.57)); arm(s1, (x - 92, y - 60), (x - 40, y - 20)); h = (x + 40, y - 40 - 30 * k); arm(s2, (x + 92, y - 90), h); c.save(); c.translate(*h); c.rotate(.12 - .25 * k); rr(-78, -4, 74, 26, 6, rgb("#DCE5E8")); rr(-10, -6, 30, 15, 6, rgb("#5A3A22")); c.restore()

GUEST = [("#E0AC7E", "#2F5DA8", "scarf"), ("#8D5B3A", "#D9A22F", "beard"), ("#C98F5F", "#C4506A", "kid")]
def guest(i, x, t, bored, cheer):
    sk, sh, kind = GUEST[i]; sk, sh = rgb(sk), rgb(sh); s = .84 if kind == "kid" else 1; asleep = bored > .72 + .08 * i
    y = 690 - abs(math.sin(t * 7 + i)) * 26 * cheer; tilt = (.32 * ease((bored - .7) * 5) * (1 if i % 2 else -1)) if asleep else .03 * math.sin(t * 1.5 + i)
    c.save(); c.translate(x, y); c.scale(s, s); rr(-62, -130, 124, 160, 46, sh)
    if cheer > .2:
        for q in (-1, 1): k = 12 * math.sin(t * 13 + i); curve((q * 52, -96), (q * 100, -120), (q * 100, -150), (q * 88, -228 + q * k), 25, sh); el(q * 88, -234 + q * k, 15, 15, sk)
    c.translate(0, -118 + (14 if asleep else 0)); c.rotate(tilt); c.translate(0, -68)
    if kind == "scarf": el(0, 4, 63, 68, rgb("#7FC9B8")); rr(-46, 40, 92, 40, 20, rgb("#7FC9B8")); el(0, 6, 46, 49, sk)
    else:
        el(0, 0, 52, 56, sk); hair = rgb("#2A1B16"); c.new_path(); c.arc(0, -7, 54, TAU * .5, TAU); c.close_path(); src(hair); c.fill()
        if kind == "kid": [el(q, -52, 15, 17, hair) for q in (-26, 0, 26)]
        if kind == "beard":
            g = 24 + 120 * cl((bored - .3) / .7); c.new_path(); c.move_to(-46, 10); c.curve_to(-44, 40 + g, 44, 40 + g, 46, 10); c.curve_to(26, 26, -26, 26, -46, 10); src(hair); c.fill()
    ink = rgb("#241612")
    if asleep:
        for q in (-1, 1): curve((q*19-10, 0), (q*19-4, 7), (q*19+4, 7), (q*19+10, 0), 4, ink)
        el(0, 27, 7, 6 + 4 * math.sin(t * 3), rgb("#5A1F1A"))
    else:
        for q in (-1, 1):
            if (t + i * .9) % 3.4 < .12: line([(q*19-7, 0), (q*19+7, 0)], 4, ink)
            else: el(q * 19, 0, 6, 8, ink); rr(q * 19 - 10, -11, 20, 15 * cl(bored * 1.3), 2, sk)
        b = 9 * (1 - bored * 2.2)
        if cheer > .2: el(0, 25, 16, 13, rgb("#5A1F1A")); el(0, 32, 9, 5, rgb("#E0667F"))
        else: curve((-13, 24), (-5, 24 + b), (5, 24 + b), (13, 24), 4.5, rgb("#5A1F1A") if kind != "beard" else rgb("#E9B9A0"))
    c.restore()
    if asleep:
        for j in range(3): k = (t * .5 + j / 3) % 1; text(x + 48 + k * 46, 470 - k * 110, "z", 26 + 30 * k, INK, math.sin(math.pi * k))

def pot(x, d, t, hands):
    k = COL[d]; j = 2 * math.sin(t * 31)
    for i in range(5): h = 12 + 6 * math.sin(t * 17 + i * 2); el(x - 36 + i * 18, 590 - h * .4, 6, h, GOLD if i % 2 else rgb("#F07A3A"), .95)
    if hands:
        line([(x + 60, 560), (x + 122, 548)], 11, rgb("#2B2320")); c.new_path(); c.move_to(x - 66, 548); c.line_to(x + 66, 548); c.line_to(x + 50, 578); c.line_to(x - 50, 578); c.close_path(); src(k); c.fill(); el(x, 548, 66, 9, rgb("#2B2320"))
        for i in range(6): u = (t * 1.5 + i / 6) % 1; el(x - 40 + i * 15 + 8 * math.sin(i), 545 - 74 * math.sin(math.pi * u) * (.6 + .4 * math.sin(i * 7)), 6, 5, (rgb("#F2C04A"), rgb("#D8432F"), rgb("#7CC36A"))[i % 3])
    else: rr(x - 58, 512 , 116, 68, 14, k); rr(x - 76, 526, 152, 10, 5, k); rr(x - 62, 502 + j, 124, 12, 6, mix(k, INK, .45)); el(x, 497 + j, 10, 8, BG); steam(x, 480, t, 3, .6, 90)

def kitchen(mode, m, t, bored=0., cheer=0., live=True):
    act = {k for k, x in T.items() if P[mode][k] <= m < P[mode][k] + x.dur} if live else set()
    src(rgb("#17483A")); c.paint()
    for i in range(15): line([(40 + i * 78, 392), (40 + i * 78, 590)], 2, rgb("#1D5747"))
    for y in (392, 458, 524): line([(40, y), (1140, y)], 2, rgb("#1D5747"))
    rr(640, 80, 250, 220, 14, rgb("#B98046")); rr(654, 94, 222, 192, 8, sky(m)); n = cl((m - 105) / 40)
    if n: el(820, 140, 24, 24, INK, n); el(811, 134, 22, 22, sky(m), n); [el(680 + (i * 53) % 180, 112 + (i * 37) % 100, 2.5, 2.5, INK, n) for i in range(8)]
    else: el(765, 170 + m * 1.4, 26, 26, GOLD, cl((105 - m) / 25))
    line([(765, 94), (765, 286)], 8, rgb("#B98046")); line([(654, 190), (876, 190)], 8, rgb("#B98046")); clockface(1010, 190, 84, m)
    rr(80, 300, 500, 16, 5, rgb("#B98046")); rest = [k for k in P[mode] if k in act and not (T[k].hands or T[k].burner or T[k].oven)]
    for i, k in enumerate(sorted(rest, key=lambda k: P[mode][k])[:3]):
        x, d = 170 + i * 160, T[k].dish; fr = (m - P[mode][k]) / T[k].dur
        if d == "flatbread": el(x, 268 - 6 * fr, 46, 16 + 26 * fr, rgb("#F0DDB4"))
        if d == "roast_chicken": dish(d, x, 298, t, .9)
        else: c.new_path(); c.arc(x, 262, 50, 0, TAU / 2); c.close_path(); c.save(); c.clip(); c.rectangle(x - 60, 262, 120, 38); src(COL[d]); c.fill(); c.restore(); d != "flatbread" and el(x, 262, 50, 10, mix(COL[d], INK, .5))
        c.new_path(); c.set_line_width(7); c.arc(x + 62, 236, 15, -TAU / 4, -TAU / 4 + TAU * fr); src(GOLD); c.stroke()
    hs = [k for k in act if T[k].hands]; tgt, a = STX["idle"], "idle"
    if cheer > .2: a = "cheer"
    elif hs:
        k = hs[0]; tgt, a = (STX[BL[mode][k]], "stir") if T[k].burner else (STX["board"], HANDSTEP.get(k.split(".")[1], "chop"))
    Cook.x += (tgt - Cook.x) * .28; cook(Cook.x, t, a if abs(tgt - Cook.x) < 60 or a in ("idle", "cheer") else "idle", 1 if a == "idle" else 0)
    rr(40, 590, 1100, 26, 6, rgb("#D9A866")); rr(56, 616, 1068, 284, 0, rgb("#2A6B57"))
    for x in (76, 312, 890): rr(x, 640, 220, 236, 8, rgb("#235C4B")); rr(x + 86, 664, 48, 9, 4, GOLD)
    rr(150, 578, 240, 14, 5, rgb("#8A5A2F"))
    if hs and not T[hs[0]].burner:
        d = T[hs[0]].dish
        if a == "knead": k = 8 * math.sin(t * 13); el(270, 566, 62 + k, 20 - k * .6, rgb("#F0DDB4"))
        elif a == "shake": dish(d, 262, 584, t, .85, hot=0)
        else: [el(205 + i * 17, 570 - (i * 7) % 9, 9, 7, (rgb("#D8432F"), rgb("#7CC36A"), rgb("#F2C04A"))[i % 3]) for i in range(5)]
    ov = [k for k in act if T[k].oven]; rr(548, 622, 330, 270, 14, rgb("#22282B")); [el(600 + i * 74, 652, 13, 13, GOLD if i < 2 or ov else SOFT) for i in range(4)]
    g = .75 + .25 * math.sin(t * 5); rr(580, 682, 266, 170, 12, mix(rgb("#14181A"), rgb("#F07A3A"), .85 * g if ov else 0))
    for k in ov[:1]: dish(T[k].dish, 713, 822, t, 1.35, hot=.8)
    line([(590, 834), (836, 834)], 4, SOFT, .6); [el(x, 590, 62, 6, BG) for x in (625, 805)]
    for k in act:
        if T[k].burner: pot(STX[BL[mode][k]], T[k].dish, t, T[k].hands)
    for i in range(3): guest(i, 1345 + i * 205, t, bored, cheer)
    rr(1216, 690, 672, 26, 8, rgb("#D9A866")); rr(1260, 716, 26, 184, 0, rgb("#A97842")); rr(1818, 716, 26, 184, 0, rgb("#A97842"))
    for i, d in enumerate(FEAST):
        r = READY[mode][d]; age = m - r
        if not live or age < 0: el(1290 + i * 131, 692, 46, 6, INK, .5); continue
        pm = (A1 if mode == ONE else A2); fly = cl((age / END[mode] * (pm[1] - pm[0]) + max(0, t - pm[1]) * (t < 34)) / .45)
        x = 713 + (1290 + i * 131 - 713) * ease(fly); y = 560 + 132 * fly - 330 * math.sin(math.pi * fly)
        cold = cl((age - 15) / 90) if RECIPES[d]["hot"] else 0; dish(d, x, y, t, 1.05, cold, 1 - cl(age / 40))
        if cold >= 1 and d == "saltah": el(x + 44 * math.sin(t * 5), y - 100 + 22 * math.sin(t * 8.3), 5, 4, BG); el(x + 44 * math.sin(t * 5), y - 106 + 22 * math.sin(t * 8.3), 7, 3, INK, .6)
    strip(mode, m, t, live)

ROWS = [("Hands", "hands", 0), ("Burner 1", "burner", 0), ("Burner 2", "burner", 1), ("Oven", "oven", 0)]
def strip(mode, m, t, live):
    src(BG); c.rectangle(0, 900, W, 180); c.fill(); X, PW = 190, 1690; sc = PW / END[mode]
    for i, (nm, at, u) in enumerate(ROWS):
        y = 914 + i * 40; text(X - 20, y + 24, nm, 25, SOFT, 1, False, "r"); rr(X, y, PW, 33, 6, rgb("#19221E"))
        if live:
            for k, l in assign_lanes(T, P[mode], at).items():
                s, e = P[mode][k], P[mode][k] + T[k].dur
                if l == u and m > s: hit = s <= m < e; rr(X + s * sc, y, (min(m, e) - s) * sc - 3, 33, 6, mix(COL[T[k].dish], INK, .35 * hit * (.5 + .5 * math.sin(t * 12.57))), 1 if T[k].hands else .62)
    if live: line([(X + min(m, END[mode]) * sc, 908), (X + min(m, END[mode]) * sc, 1070)], 4, GOLD)

def hm(m): m = int(START + m); return f"{m // 60}:{m % 60:02d}"
def sign(big, small, col=INK, k=1.):
    c.save(); c.translate(1552, 180); c.scale(k, k); rr(-316, -138, 632, 268, 26, BG, .88); text(0, 28, big, 150, col, 1, True, "c"); text(0, 96, small, 38, INK, 1, False, "c"); c.restore()
rnd = random.Random(8); CONF = [(rnd.uniform(0, W), rnd.uniform(-700, -20), rnd.uniform(330, 620), rnd.choice(list(COL.values())), rnd.uniform(0, 6)) for _ in range(150)]

def frame(t):
    if t < 4:
        kitchen(ONE, 0, t, 0, 0, live=False); src(BG); c.rectangle(0, 900, W, 180); c.fill(); text(90, 1016, "Dinner is at 7.", 92, INK, ease((t - .2) / .4)); text(W - 90, 1014, "Five dishes. One cook.", 60, GOLD, ease((t - 1.3) / .4), True, "r")
        sign("19:00", "dinner", EM, max(.001, back((t - .3) / .4))) if t < 2.5 else sign("17:37", "time now", INK, .85 + .15 * back((t - 2.5) / .35))
    elif t < 16.6:
        m = cl((t - A1[0]) / (A1[1] - A1[0])) * END[ONE]; kitchen(ONE, m, t, cl((m - 83) / 170))
        late = m > 83
        if t < A1[1]: sign(hm(m), "One dish at a time" if not late else f"{int(m) - 83} min late", GOLD if late else INK)
        else: sign(hm(m), f"{END[ONE]} minutes. The stew is cold.", BAD, 1 + .06 * math.sin(math.pi * cl((t - A1[1]) / .3)))
    elif t < 18:
        k = (t - 16.6) / 1.4; m = END[ONE] * (1 - ease(k)); kitchen(ONE, m, 40 - t * 3, cl((m - 83) / 170)); sign(hm(m), "Rewind", EM)
        r = random.Random(int(t * 30)); [rr(0, r.uniform(0, H), W, r.uniform(2, 14), 0, INK, r.uniform(.05, .2)) for _ in range(14)]
    elif t < 34:
        m = cl((t - A2[0]) / (A2[1] - A2[0])) * END[OPT]; done = t >= A2[1]; ch = ease((t - A2[1]) / .25) if done else 0
        kitchen(OPT, m if not done else END[OPT] + .01, t, 0, ch)
        if t < 19: sign(hm(0), "Same food. Same kitchen.", INK)
        elif not done: sign(hm(m), "Everything overlaps" if m < 45 else "All set to land at 7")
        else:
            sign("19:00", f"{END[OPT]} minutes. Everything hot.", EM, back((t - A2[1]) / .35) * .15 + .85)
            u = t - A2[1]; [(c.save(), c.translate(x + 30 * math.sin(u * 3 + p), y0 + v * u * 1.1 + 200 * u), c.rotate(p + u * 5), rr(-9, -5, 18, 10, 2, col), c.restore()) for x, y0, v, col, p in CONF]
            if u < .12: src(INK, .6 * (1 - u / .12)); c.paint()
    elif t < 38.5:
        u = t - 34; src(rgb("#0E2A22")); c.paint(); text(W/2, 170, "The same dinner", 56, SOFT, ease(u / .4), False, "c")
        for i, (n, l, col) in enumerate(((END[ONE], "one dish at a time", rgb("#6F8179")), (END["count_back"], "counting back from dinner, by hand", GOLD), (END[OPT], "optimised", EM))):
            k = ease((u - .3 - i * .75) / .6); y = 270 + i * 205
            if k > 0: rr(200, y, 1520 * n / END[ONE] * k, 92, 10, col); text(200 + 1520 * n / END[ONE] * k - 24 if n > 150 else 200 + 1520 * n / END[ONE] * k + 24, y + 67, f"{int(n * k)} min", 62, BG if n > 150 else INK, 1, True, "r" if n > 150 else "l"); text(200, y + 138, l, 34, SOFT, k, False)
        text(W/2, 960, "Counting back is free. Try it even without the app.", 42, INK, ease((u - 2.6) / .4), False, "c")
    elif t < 43.5:
        u = t - 38.5; src(rgb("#0E2A22")); c.paint(); km = SUM["kitchen_change_min"]; text(W/2, 130, f"Tested on {SUM['menus']:,} menus", 50, SOFT, 1, False, "c")
        for i, (h, v, col, at, r) in enumerate((("Buy a third burner?", f"saves {-km['third burner']:.1f} min", BAD, 0, 1.0), ("Invite a friend to cook?", f"saves {-km['second cook']:.1f} min", EM, 2.0, 3.0))):
            k = back((u - at) / .45) if u > at else 0
            if k <= 0: continue
            x = 510 + i * 900; c.save(); c.translate(x, 560); c.scale(k, k); rr(-400, -350, 800, 740, 30, rgb("#17483A")); text(0, -262, h, 54, INK, 1, True, "c")
            if i == 0:
                rr(-240, 60, 480, 26, 8, rgb("#22282B"))
                for j in range(3):
                    [el(-160 + j * 160 - 28 + q * 14, 50 - 6 * math.sin(t * 17 + q), 6, 17 + 5 * math.sin(t * 15 + q * 2), GOLD if q % 2 else rgb("#F07A3A")) for q in range(5)] if j < 2 or u < r else None
                    j < 2 and rr(-212 + j * 160, -36, 104, 68, 12, list(COL.values())[j * 2])
                text(160, 22 if u < r else 40, "?" if u < r else "unused", 90 if u < r else 30, SOFT, 1, True, "c")
            else:
                c.save(); c.scale(.72, .72); c.translate(-130, -440); cook(0, t, "stir"); c.translate(260, 0); cook(0, t + 1, "chop"); c.restore(); rr(-240, 104, 480, 20, 8, rgb("#D9A866"))
            if u > r: q = back((u - r) / .35); text(0, 250, v, 92 * max(q, .01), col, 1, True, "c")
            c.restore()
        if u > 3.7: text(W/2, 1030, "Your hands are the bottleneck.", 54, INK, ease((u - 3.7) / .3), True, "c")
    else:
        u = t - 43.5; src(rgb("#0E2A22")); c.paint(); k = back(u / .5); text(W/2, 330, "Dinner Job Shop", 150 * max(.01, k), INK, 1, True, "c")
        text(W/2, 430, "Plan tonight's dinner in your browser", 50, SOFT, ease((u - .4) / .4), False, "c")
        for i, d in enumerate(FEAST): q = back((u - .3 - i * .1) / .4) if u > .3 + i * .1 else 0; q > 0 and dish(d, 500 + i * 230, 760, t, 1.7 * q)
        rr(180, 760, 1560, 20, 8, rgb("#D9A866")); text(W/2, 910, "muat01.github.io/dinner-job-shop", 56, EM, ease((u - .8) / .4), True, "c")
    for b in (34, 38.5, 43.5):
        if abs(t - b) < .2: src(BG, 1 - abs(t - b) / .2); c.paint()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "sound":
        for t in map(float, sys.argv[1:]):
            for i in range(12, -1, -1): frame(t - i / FPS)
            sf.write_to_png(f"/tmp/v_{t}.png")
        sys.exit()
    score(P, T, {ONE: (*A1, END[ONE]), OPT: (*A2, END[OPT])}, dict(lane=BL[OPT], snore=(12.6, 13.9), rewind=16.6, groove=18.0, numbers=34.0, end=43.5, pops=(34.3, 35.05, 35.8, 38.5, 40.5), buzz=39.5, ding=41.5), DUR, "/tmp/score.wav")
    if len(sys.argv) > 1:                             # python make_video.py sound: new soundtrack, same pictures
        subprocess.run("ffmpeg -y -loglevel error -i docs/dinner-job-shop.mp4 -i /tmp/score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart /tmp/new.mp4".split(), check=True)
        import shutil; shutil.move("/tmp/new.mp4", "docs/dinner-job-shop.mp4"); sys.exit()
    p = subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {FPS} -i - -i /tmp/score.wav -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest docs/dinner-job-shop.mp4".split(), stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): frame(i / FPS); sf.flush(); p.stdin.write(bytes(sf.get_data()))
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "24", "-t", "10", "-i", "docs/dinner-job-shop.mp4", "-vf", "fps=12,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none", "docs/dinner-job-shop.gif"])
