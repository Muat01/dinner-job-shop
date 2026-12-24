"""Soundtrack for the video, synthesised from the schedule itself (no samples, no downloads).
Hands play the wood block, burner 1 the bass, burner 2 the hi-hat, the oven the chords, resting food a shaker.
Every step that starts plays one plucked note; each dish has its own pitch."""
import numpy as np
from scipy.signal import lfilter, butter
from scipy.io import wavfile
SR = 44100
rng = np.random.default_rng(3)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda t, a, d: np.minimum(1, t / a) * np.exp(-t / d)
def filt(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)
noise = lambda d: rng.normal(size=int(d * SR))

def pluck(m, d=1.4, bright=.5):
    N = int(SR / hz(m)); x = np.zeros(int(d * SR)); x[:N] = rng.uniform(-1, 1, N)
    x = lfilter([bright, 1 - bright], [1], x); a = np.zeros(N + 2); a[0] = 1; a[N] = a[N + 1] = -.4975
    y = lfilter([1], a, x); return y / (np.abs(y).max() + 1e-9) * np.minimum(1, (d - T(d)) / .05)
def kick(): t = T(.28); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t / .09)
def wood(m=79): t = T(.09); return (np.sin(2 * np.pi * hz(m) * t) + .5 * np.sin(2 * np.pi * hz(m) * 2.7 * t)) * np.exp(-t / .016)
def hat(d=.05): return filt(noise(d + .03), 7000, 15000) * np.exp(-T(d + .03) / d * 2.5)
def snap(): return filt(noise(.16), 1200, 5000) * np.exp(-T(.16) / .04)
def bass(m, d=.42): t = T(d); f = hz(m); return (np.sin(2*np.pi*f*t) + .35*np.sin(4*np.pi*f*t) + .12*np.sin(6*np.pi*f*t)) * env(t, .006, d * .6) * np.minimum(1, (d - t) / .03)
def pad(ms, d): t = T(d); e = np.minimum(1, t / .12) * np.minimum(1, (d - t) / .15); return sum(np.sin(2*np.pi*hz(m)*t + .4*np.sin(2*np.pi*hz(m)*t)) + .4*np.sin(2*np.pi*hz(m)*1.004*t) for m in ms) * e / len(ms)
def bell(m, d=2.6): t = T(d); f = hz(m); return sum(a * np.sin(2*np.pi*f*r*t) * np.exp(-t / (d * q)) for r, a, q in ((1, 1, .3), (2.76, .5, .16), (5.4, .25, .08), (.5, .3, .35)))
def brass(m0, m1, d): t = T(d); f = hz(m0 + (m1 - m0) * (t / d) ** 2) * (1 + .012 * np.sin(2*np.pi*6*t) * np.minimum(1, t / .3)); ph = 2*np.pi*np.cumsum(f)/SR; x = sum(np.sin(k*ph)/k for k in range(1, 12)); b, a = butter(2, 1100/(SR/2)); return lfilter(b, a, x) * np.minimum(1, t/.04) * np.minimum(1, (d - t)/.1)
def whoosh(d, up=True): n = noise(d); t = T(d); k = t / d if up else 1 - t / d; lo = filt(n, 200, 900); hi = filt(n, 1500, 6000); return (lo * (1 - k) + hi * k) * np.sin(np.pi * t / d) ** 1.5
def snore(): t = T(1.1); return filt(noise(1.1), 90, 420) * np.sin(np.pi * t / 1.1) ** 2 * (.6 + .4 * np.sign(np.sin(2*np.pi*34*t)))
def pop(m): t = T(.12); return np.sin(2*np.pi*np.cumsum(hz(m) * (1 + 1.2 * t / .12))/SR) * np.exp(-t/.035)


def score(plans, tasks, clock, marks, dur, path):
    """clock[name] = (t0, t1, minutes): video seconds for minute 0 and the last minute of that plan."""
    L, R = np.zeros(int((dur + 3) * SR)), np.zeros(int((dur + 3) * SR))
    def put(x, t, g=.3, pan=0.):
        i = int(t * SR); L[i:i+len(x)] += x * g * np.sqrt((1 - pan) / 2) * 1.41; R[i:i+len(x)] += x * g * np.sqrt((1 + pan) / 2) * 1.41
    q = lambda t: round(t * 8) / 8
    note = {"saltah": 62, "roast_chicken": 69, "spiced_rice": 65, "flatbread": 72, "sahawiq": 76}
    pan = dict(zip(note, (-.5, .2, .4, -.2, .6)))
    sec = lambda n, m: clock[n][0] + m / clock[n][2] * (clock[n][1] - clock[n][0])
    on = lambda n, sel, t: any(sec(n, plans[n][k]) <= t < sec(n, plans[n][k] + x.dur) for k, x in tasks.items() if sel(x))
    lane = marks["lane"]
    # hook
    for i, m in enumerate((62, 65, 69, 72, 69, 65, 69, 74)): put(pluck(m), i * .5, .62, -.2 + .05 * i)
    # act 1: a ticking clock, one lonely instrument at a time
    n = "one_at_a_time"; a, b, _ = clock[n]
    for t in np.arange(4, b, .5): put(wood(88 if round(t * 2) % 2 else 84), t, .16, .3)
    for k, x in tasks.items():
        s = q(sec(n, plans[n][k])); put(pluck(note[x.dish] - 12, 1.2), s, .55, pan[x.dish])
        if x.hands:
            for u in np.arange(s, sec(n, plans[n][k] + x.dur), .125): put(wood(76), u, .22, -.4)
        if x.burner: d = max(.2, sec(n, plans[n][k] + x.dur) - s); put(filt(noise(d), 2500, 9000) * np.minimum(1, (d - T(d)) / .1), s, .06)
    for t in marks["snore"]: put(snore(), t, .8, .5)
    for i, (m0, m1, d) in enumerate(((58, 57, .32), (57, 56, .32), (56, 55, .32), (55, 53, .95))): put(brass(m0, m1, d), b + .1 + i * .34, .17)
    put(whoosh(1.4), marks["rewind"], .5); t = T(1.3); put(np.sin(2*np.pi*np.cumsum(300 + 900 * (t/1.3)**2 + 120*np.sin(2*np.pi*11*t))/SR) * np.sin(np.pi*t/1.3), marks["rewind"], .07)
    # act 2: the same instruments, together
    n = "optimal"; a, b, _ = clock[n]; CH = [(50, (65, 69, 72, 76)), (43, (65, 71, 74, 76)), (45, (64, 67, 72, 76)), (46, (65, 69, 74, 77))]
    stop = b - .5
    for i, t in enumerate(np.arange(marks["groove"], stop, .125)):
        root, ch = CH[int((t - marks["groove"]) // 2) % 4]; s = i % 16
        if s % 4 == 0: put(kick(), t, .5)
        if on(n, lambda x: x.hands, t) and s in (0, 2, 3, 6, 8, 10, 11, 14): put(wood(79 if s % 8 else 84), t, .2, -.4)
        if on(n, lambda x: x.burner and lane[x.key] == 0, t) and s in (0, 3, 6, 8, 11, 14): put(bass(root - 12 + (12 if s in (6, 14) else 0), .3), t, .42)
        if on(n, lambda x: x.burner and lane[x.key] == 1, t): put(hat(.03 if s % 4 != 2 else .1), t, .16, .35)
        if on(n, lambda x: not (x.hands or x.burner or x.oven), t): put(hat(.02), t, .06 + .04 * (s % 2), -.6)
        if on(n, lambda x: x.oven, t) and s in (0, 6, 12): put(pad(ch, .6), t, .13, .1)
        if s % 8 == 4 and t > a + (b - a) * .5: put(snap(), t, .22)
    for k, x in tasks.items(): put(pluck(note[x.dish] + 12, 1.5, .8), q(sec(n, plans[n][k])), .3, pan[x.dish])
    put(whoosh(.5), b - .5, .4)
    for m in (74, 78, 81, 86): put(bell(m), b, .13, (m - 80) / 12)
    put(pad((50, 57, 62, 66, 69), 2.6), b, .22); put(kick(), b, .8); put(bass(38, 1.6), b, .5)
    for i in range(14): put(pop(int(rng.integers(70, 90))), b + .15 + i * .09, .1, rng.uniform(-.8, .8))
    # results: light groove
    for i, t in enumerate(np.arange(marks["numbers"], marks["end"], .125)):
        root, ch = CH[int((t - marks["numbers"]) // 2) % 4]; s = i % 16
        if s % 4 == 0: put(kick(), t, .4)
        if s in (0, 3, 6, 8, 11, 14): put(bass(root - 12, .3), t, .34)
        if s % 2: put(hat(), t, .08, .3)
        if s % 8 == 4: put(snap(), t, .18)
        if s in (0, 6, 12): put(pad(ch, .6), t, .1)
        if s in (2, 5, 10, 13): put(pluck(ch[(i // 3) % 4] + 12, .8, .8), t, .13, .4 * (-1) ** i)
    for t in marks["pops"]: put(pop(74), t, .22)
    t = T(.45); put(np.sign(np.sin(2*np.pi*98*t)) * np.minimum(1, (.45 - t)/.05), marks["buzz"], .1)
    put(bell(86, 1.6), marks["ding"], .2); put(bell(81, 1.6), marks["ding"] + .12, .16)
    for i, m in enumerate((62, 66, 69, 74, 78)): put(pluck(m, 2.4, .7), marks["end"] + i * .07, .3, -.4 + .2 * i)
    put(pad((50, 57, 62, 66), 3.2), marks["end"], .2); put(bell(86), marks["end"] + .4, .12)
    x = np.stack([L, R], 1)[:int(dur * SR)]
    e = sum(np.roll(x[:, ::-1], int(d * SR), 0) * g for d, g in ((.031, .1), (.047, .08), (.071, .06), (.113, .04))); x = x + e
    x = np.tanh(x * 1.5) ; x *= .89 / np.abs(x).max(); f = int(.6 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    wavfile.write(path, SR, (x * 32767).astype(np.int16))
