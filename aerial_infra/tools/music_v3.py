"""Original score for the V3 film, fully synthesised (no samples): warm piano, pad, soft four-on-the-floor, cues on picture.
Usage: python3 tools/music_v3.py out.wav"""
import json, os, sys, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
# scene pace comes from the film itself: S(scene, frame inside the scene) -> seconds
_J = json.load(open(os.path.join(os.path.dirname(__file__), "../video/src/v3/timing.json"))); START, _a = {}, 0
for _s in _J["scenes"]: START[_s["name"]] = (_a, _s); _a += _s["dur"]
def S(n, f):
    a, s = START[n]; k = s["act"] * s["v"]
    return (a + (f * s["v"] if f <= s["act"] else k + (f - s["act"]) * (s["dur"] + _J["T"] - k) / (s["orig"] + 9 - s["act"]))) / 30
SR = 48000; DUR = _a / 30; N = int(SR * DUR); BEAT = 0.5
rng = np.random.default_rng(11)
bus = {k: np.zeros((N, 2)) for k in ("duck", "dry", "verb")}
def f2t(fr): return fr / 30
def add(sig, t, g=1.0, pan=0.0, to="dry", send=0.0):
    i = int(t * SR)
    if i < 0: sig, i = sig[-i:], 0
    j = min(N, i + len(sig))
    if j <= i: return
    st = np.outer(sig[:j - i] * g, [np.sqrt(.5 * (1 - pan)), np.sqrt(.5 * (1 + pan))])
    bus[to][i:j] += st
    if send: bus["verb"][i:j] += st * send
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, fc, o=2): return sosfilt(butter(o, np.array(fc) / (SR / 2), kind, output="sos"), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)

def piano(m, d=1.8, vel=1.0):
    t = T(d); f = hz(m); out = np.zeros(len(t))
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 9000: break
        amp = (0.62 ** (k - 1)) * (vel ** (k * .35))
        for det in (-.0006, .0007): out += amp * .5 * np.sin(2 * np.pi * fk * (1 + det) * t + k) * np.exp(-t * (1.5 + .55 * k) * (f / 330) ** .4)
    ham = filt(rng.standard_normal(len(t)), "low", 1800) * np.exp(-t / .012) * .10
    return (out + ham) * np.minimum(1, t / .004) * np.clip((d - t) / .08, 0, 1) * vel
def pad(m, d):
    t = T(d + .5); f = hz(m); x = np.zeros(len(t))
    for det in (-.006, -.002, .003, .007): x += 2 * ((t * f * (1 + det) + rng.random()) % 1) - 1
    e = np.minimum(1, t / .35) * np.clip((d + .5 - t) / .5, 0, 1)
    return x / 4 * e

# harmony: (start, length, bass, chord)
D, A, Bm, G = (38, [62, 66, 69, 74]), (33, [61, 64, 69, 73]), (35, [62, 66, 71, 74]), (31, [62, 67, 71, 74])
GROOVE, BREAK, BUILD, FIN, LOGO = S("Growth", 0), S("People", 0), S("End", 0), S("End", 60), S("Logo", 0)
SEQ = [(0, 2, *G), (2, 2, *A), (4, 2, *Bm)]; _t = GROOVE
for _i in range(99):
    if _t >= BREAK - 1e-6: break
    _d = min(2, BREAK - _t); SEQ.append((_t, _d, *[D, A, Bm, G][_i % 4])); _t += _d
SEQ += [(BREAK, (BUILD - BREAK) / 2, *Bm), ((BREAK + BUILD) / 2, (BUILD - BREAK) / 2, *G), (BUILD, FIN - BUILD, *A), (FIN, 1.5, *D), (FIN + 1.5, LOGO - FIN - 1.5, *G), (LOGO, DUR - LOGO, *D)]
def chord_at(t): return [c for c in SEQ if c[0] <= t + 1e-6][-1]

for t0, d, b, ch in SEQ:
    for i, m in enumerate(ch):
        p = pad(m - 12 if i < 2 else m, d); bright = 900 if t0 < GROOVE else 1500 if t0 < BREAK else 1000 if t0 < BUILD else 1900
        add(filt(p, "low", bright), t0, .038 if BREAK <= t0 < BUILD else .10 if t0 >= FIN else .055, (-.6, .5, -.25, .6)[i], "duck", .5)
    for m, dl in zip([b + 12] + ch, (0, .012, .02, .03, .04)): add(piano(m, min(d + 1.2, 4.5), .85), t0 + dl, .16, 0, "dry", .35)

# piano figure in eighths / sixteenths
t = 0.0; k = 0
while t < LOGO + 1.5:
    ch = chord_at(t)[3]; st = BEAT / 2 if (t < GROOVE or BREAK <= t < BUILD or t >= LOGO) else BEAT / 4
    pat = [0, 2, 1, 3, 2, 1, 3, 2]; m = ch[pat[k % 8]] + (12 if k % 8 in (3, 6) else 0)
    v = .5 + .3 * (k % 4 == 0) + (.15 if BUILD <= t < LOGO else 0) - (.12 * (t - LOGO) if t > LOGO else 0)
    add(piano(m, .9, v), t, .19, .35 if k % 2 else -.35, "duck" if GROOVE <= t < BREAK else "dry", .4); t += st; k += 1

# rhythm
def kick():
    t = T(.4); return np.sin(2 * np.pi * np.cumsum(46 + 95 * np.exp(-t / .028)) / SR) * np.exp(-t / .15) * np.minimum(1, t / .002) + filt(rng.standard_normal(len(t)), "low", 3000) * np.exp(-t / .004) * .12
def clap():
    t = T(.3); x = filt(rng.standard_normal(len(t)), "band", [1000, 5200])
    return x * (sum((t >= o) * np.exp(-np.maximum(0, t - o) / .007) for o in (0, .011, .021)) * .6 + np.exp(-t / .08) * .5)
def shaker(v=1):
    t = T(.09); return filt(rng.standard_normal(len(t)), "high", 6500) * np.minimum(1, t / .012) * np.exp(-t / .028) * v
kicks = list(np.arange(GROOVE, BREAK - 1e-6, BEAT)) + list(np.arange(FIN, LOGO - 1e-6, BEAT)); K, CL = kick(), clap()
for i, t in enumerate(kicks):
    add(K, t, .36)
    if i % 2: add(CL, t, .16, .05, "dry", .5)
    for j in range(4): add(shaker((.5, .7, 1, .6)[j]), t + j * BEAT / 4, .12, .3)
    b = chord_at(t)[2]; x = T(.24)
    s = np.sin(2 * np.pi * hz(b) * x) + .35 * np.sin(4 * np.pi * hz(b) * x) + .12 * np.sin(6 * np.pi * hz(b) * x)
    for o in (BEAT / 2, BEAT * .75): add(s * np.minimum(1, x / .006) * np.clip((.24 - x) / .06, 0, 1), t + o, .17 if o == BEAT / 2 else .11, 0, "duck")
for i in range(16):                                      # snare-less build: claps doubling up into the finale
    t = FIN - 2 + i * BEAT / 4
    if i % (2 if i < 8 else 1) == 0: add(CL, t, .03 + .006 * i, 0, "dry", .6)

# transitions and picture cues
def sweep(d, f0, f1, peak=1.0):
    x = rng.standard_normal(int(d * SR)); o = np.zeros(len(x)); H = 1024; w = np.hanning(2 * H)
    for i in range(0, len(x) - 2 * H, H): c = f0 * (f1 / f0) ** (i / len(x)); o[i:i + 2 * H] += filt(x[i:i + 2 * H], "band", [c * .7, min(c * 1.5, 20000)], 1) * w
    q = np.arange(len(x)) / len(x); return o * np.where(q < peak, (q / peak) ** 2, ((1 - q) / max(1 - peak, 1e-3)) ** 1.5)
def boom(d=2.2):
    t = T(d); return np.sin(2 * np.pi * np.cumsum(36 + 50 * np.exp(-t / .07)) / SR) * np.exp(-t / .55) * np.minimum(1, t / .003)
def bell(m, d=2.6):
    t = T(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for a, r, q in ((1, 1, 1.6), (.35, 2.01, 2.6), (.18, 3.9, 5))) * np.minimum(1, t / .002)
def thud():
    t = T(.22); return np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t / .02)) / SR) * np.exp(-t / .06) + filt(rng.standard_normal(len(t)), "low", 900) * np.exp(-t / .02) * .4
def crackle(d, dens, v=1):                                 # welding / spark fizz
    n = int(d * SR); x = np.zeros(n); k = rng.integers(0, n, int(d * dens)); x[k] = rng.standard_normal(len(k)) * rng.random(len(k)) ** 2
    e = np.exp(-T(.004) / .0012); return (filt(fftconvolve(x, e)[:n], "high", 2500) + filt(rng.standard_normal(n), "band", [4000, 11000]) * .05) * v
def tube(m, d=.9):                                        # a neon numeral striking: stutter, then a short mains hum with its fifth
    t = T(d); g = np.interp(t, [0, .03, .034, .066, .07, .1, .104, .13, .134, d], [1, 1, .1, .1, 1, 1, .3, .3, 1, 1]); f = hz(m)
    h = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3, 5, 7)); return h * g * np.exp(-t / .3) * np.minimum(1, t / .001) + filt(rng.standard_normal(len(t)), "high", 5000) * np.exp(-t / .02) * .5
def clunk():                                              # big stage lamp relay
    t = T(.5); return thud_like(t) + filt(rng.standard_normal(len(t)), "band", [1200, 5200]) * np.exp(-t / .012) * .7 + np.sin(2 * np.pi * 410 * t) * np.exp(-t / .05) * .18
def thud_like(t): return np.sin(2 * np.pi * np.cumsum(58 + 90 * np.exp(-t / .02)) / SR) * np.exp(-t / .11)
def rumble(d):                                            # hangar doors
    t = T(d); x = filt(rng.standard_normal(len(t)), "band", [45, 260]); return x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7 * (1 + .25 * np.sin(2 * np.pi * 13 * t))
def steel(d=3):                                           # tonne of steel meeting its feet
    t = T(d); return sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t * q) for a, f, q in ((1, 146.8, 2.2), (.7, 220.5, 2.8), (.5, 371, 4), (.35, 588, 5), (.25, 913, 7), (.15, 1480, 10))) * np.minimum(1, t / .001)
CUTS = [START[s["name"]][0] for s in _J["scenes"][1:]]
for i, c in enumerate(CUTS): add(sweep(.7, 500, 5000, .62), f2t(c) - .43, .16, (-.3, .3)[i % 2], "dry", .3)
add(crackle(1.45, 900), 0, .5, .35, "dry", .25); add(sweep(.55, 6000, 500, .15), S("Intro", 31), .3, 0, "dry", .4)   # bolt, spark bloom, pull back
for i, a in enumerate((66, 74, 82, 90)): add(tube((50, 50, 57, 62)[i]), S("Intro", a), .09 + .02 * (i == 3), -.5 + .33 * i, "dry", .5)
add(sweep(1.4, 300, 7000), GROOVE - 1.4, .13, 0, "dry", .3); add(sweep(2.0, 300, 8000), FIN - 2.0, .2, 0, "dry", .3)
add(boom(), GROOVE, .4); add(boom(3), FIN, .6, 0, "dry", .2); add(steel(), FIN, .10, .3, "dry", .8); add(crackle(.8, 1400), FIN, .55, .3, "dry", .3)
for i, a in enumerate((6, 15, 22, 30, 38)): add(clunk(), S("Fleet", a), .30, (-.6, .6, -.3, .3, 0)[i], "dry", .7)     # spotlights
add(rumble(1.7), S("Fleet", 46), .55, 0, "dry", .3); add(boom(1.6), S("Fleet", 60), .22)                             # doors
for a, m in zip((8, 23, 38, 53), (74, 76, 78, 81)): add(bell(m), S("Countries", a + 4), .07, 0, "dry", .7)               # countries
for i, a in enumerate((0, 6, 12, 18, 25)):                                                                        # towers climbing, the gold one switching on
    add(thud(), S("Growth", a), .34, -.6 + .3 * i, "dry", .5); add(sweep(.8, 250 + 60 * i, 1500 + 500 * i, .85), S("Growth", a), .10, -.6 + .3 * i, "dry", .3)
add(tube(57, .8), S("Growth", 42), .09, .3, "dry", .5); add(boom(1.4), S("Growth", 43), .24); add(bell(81), S("Growth", 43), .05, .3, "dry", .8)
def tick(): t = T(.05); return filt(rng.standard_normal(len(t)), "band", [2200, 5200]) * np.exp(-t / .005) + np.sin(2 * np.pi * 1700 * t) * np.exp(-t / .009) * .4
for i in range(12): add(tick(), S("Hours", 6 + i * 3), .13, -.5 if i % 2 else .5, "dry", .4)                       # the night clock
add(boom(1.6), S("Hours", 40), .24); add(bell(74, 3), S("Hours", 41), .045, 0, "dry", .8)
for i in range(1, 200): add(tick(), S("Safety", 5 + 33 * (i / 200) ** .62), .045, rng.uniform(-.7, .7), "dry", .15) # helmets
add(boom(1.6), S("Safety", 39), .28); add(bell(86, 3), S("Safety", 42), .05, 0, "dry", .8)                            # shield closes
for i, m in enumerate((74, 78, 81, 86, 90)): add(bell(m), S("Stars", 5 + i * 7), .06, -.5 + .25 * i, "dry", .8); add(tube((50, 54, 57, 62, 66)[i], .8), S("Stars", 5 + i * 7), .07, -.5 + .25 * i, "dry", .5)   # stars
for i, m in enumerate((62, 69, 74, 78, 81, 86)): add(bell(m, 3.4), FIN + .1 + i * .09, .05, -.3 + .12 * i, "dry", .8)

for a, g in ((2, .26), (6, .24), (10, .2)): add(clunk(), f2t(675 + a), g, (-.4, .4, 0)[a // 4], "dry", .7)           # stage power
add(tube(50), S("People", 14), .10, -.5, "dry", .5); add(tube(57), S("People", 19), .08, -.2, "dry", .5); add(boom(1.6), S("People", 22), .2)

add(sweep(1.1, 900, 9000, .5), LOGO - .5, .16, 0, "dry", .5)                                                        # white opens, the mark assembles
for f, m in ((4, 74), (14, 78), (30, 81), (42, 86)): add(bell(m, 3.2), S("Logo", f), .06, 0, "dry", .8)
add(boom(2.4), S("Logo", 30), .3); add(piano(50, 4, .9), S("Logo", 30), .2, 0, "dry", .4)

# sidechain, room, glue
duck = np.ones(N)
for t in kicks:
    i = int(t * SR); e = 1 - .55 * np.exp(-np.arange(int(.4 * SR)) / SR / .11); duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e[:N - i])
ir_t = T(2.4); wet = np.stack([fftconvolve(bus["verb"][:, c], filt(rng.standard_normal(len(ir_t)), "band", [220, 6500], 1) * np.exp(-ir_t / .5) * np.minimum(1, ir_t / .01))[:N] for c in (0, 1)], 1)
mix = bus["duck"] * duck[:, None] + bus["dry"] + wet * .035
mix = np.stack([filt(mix[:, c], "high", 28) for c in (0, 1)], 1); mix /= np.abs(mix).max(); mix = np.tanh(mix * 1.7) / np.tanh(1.7)
fade = np.ones(N); n = int(1.6 * SR); fade[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 1.3; mix *= fade[:, None] * .89
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
