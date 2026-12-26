"""Original soundtrack for the 56.0 s film: 120 bpm, F major. Everything stops on STOP 2026 (44.73 s) and returns on START 2027 (46.40 s). -> output/film_music.wav"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import *
from synth import filt, nz, hz
STOP, START, LOGO = 1342 / 30, 1392 / 30, 1392 / 30 + 5.5; fr = lambda f: f / 30
F_, Dm, Bb, C_, Gm, Am = (60, 65, 69, 72, 77), (62, 65, 69, 74, 77), (58, 65, 70, 74, 77), (60, 64, 67, 72, 76), (58, 62, 67, 70, 74), (60, 64, 69, 72, 76)
R = {id(F_): 41, id(Dm): 38, id(Bb): 46, id(C_): 36, id(Gm): 43, id(Am): 45}; R[id(Bb)] = 34 + 12
def saw(m, d, dec=3., bright=5.):                                   # rounded synth pluck
    t = T(d); f = hz(m); return sum(np.sin(TAU * f * k * t + k) / k * np.exp(-t * (dec + k * .9)) * np.exp(-k / bright) for k in range(1, 16) if k * f < 11000) * (1 - np.exp(-t / .002)) * np.clip((d - t) / .05, 0, 1)
def stab(ch, d=.35):                                                # brassy chord hit
    t = T(d + .1); o = np.zeros((len(t), 2))
    for i, m in enumerate(ch):
        for det, c in ((-.004, 0), (.004, 1)): f = hz(m) * (1 + det); o[:, c] += sum(np.sin(TAU * f * k * t + i) / k * np.exp(-k / (3 + 6 * np.exp(-3 * 0))) for k in range(1, 12) if k * f < 9000)
    return o * (np.minimum(1, t / .012) * np.exp(-t * 2.2) * np.clip((d + .1 - t) / .1, 0, 1))[:, None] * .4
def snare(): t = T(.22); return filt(nz(len(t)), 'band', [1400, 8000]) * np.exp(-t / .055) * .7 + np.sin(TAU * 190 * t) * np.exp(-t / .045) * .5
def click(f=1500, body=120):                                        # a chunky industrial push button: down, then the contact
    t = T(.16); a = filt(nz(len(t)), 'band', [900, 6000]) * np.exp(-t / .004) * .8 + np.sin(TAU * body * t) * np.exp(-t / .030) * .9 + np.sin(TAU * f * t) * np.exp(-t / .010) * .25
    u = np.maximum(t - .045, 0); return a + (filt(nz(len(t)), 'band', [2000, 9000]) * np.exp(-u / .003) * .45 + np.sin(TAU * f * 1.4 * u) * np.exp(-u / .008) * .2) * (t >= .045)
def boom(d=1.8): t = T(d); return np.sin(TAU * (43 * t + 60 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / .5) * np.minimum(1, t / .003) + filt(nz(len(t)), 'low', 500) * np.exp(-t / .05) * .35
def riser(d, lo=300, hi=6000): return sweep(d, lo, hi, .97, 2.4)
def motor(d):                                                       # hoist running
    t = T(d); s = np.minimum(1, t / .35) * np.clip((d - t) / .35, 0, 1); ph = TAU * np.cumsum(70 + 62 * s) / SR; return (np.sin(ph) * .5 + np.sin(2 * ph) * .35 + np.sin(5.02 * ph) * .22 + filt(nz(len(t)), 'band', [500, 2200]) * .25) * s
def whoosh(d=.5, lo=250, hi=2600): return sweep(d, lo, hi, .5)
# chords by start time (s)
CH = [(6, F_), (8, Dm), (10, Bb), (11, C_), (12, F_), (14, Am), (15, Dm), (16, Bb), (17, Bb), (18, Gm), (20, Dm), (22, Bb), (23, C_), (24, F_), (26, C_), (28, Dm), (30, Bb), (32, F_), (33, C_), (34, Bb), (36, C_), (38, F_), (40, Dm), (42, Bb), (43, C_), (44, F_)]
def ch(t): return [c for a, c in CH if a <= t + 1e-6][-1]
MEL = {F_: [(0, 81), (.5, 84), (1, 84), (1.5, 86), (2, 84), (3, 81), (3.5, 79)], Dm: [(0, 81), (.5, 77), (1, 81), (1.5, 84), (2, 86), (3, 84), (3.5, 81)], Bb: [(0, 82), (.5, 86), (1, 86), (1.5, 84), (2, 82), (3, 81), (3.5, 79)], C_: [(0, 79), (.5, 84), (1, 84), (1.5, 86), (2, 88), (3, 86), (3.5, 84)], Am: [(0, 84), (.5, 81), (1, 84), (1.5, 88), (2, 86), (3, 84), (3.5, 81)], Gm: [(0, 82), (.5, 79), (1, 82), (1.5, 86), (2, 84), (3, 82), (3.5, 79)]}
def drums(a, b, lvl=1., four=False, hats=True):
    for i in range(int(round((b - a) * 2))):
        t = a + i * .5
        if t >= STOP - .02 and t < START - .01: continue
        if four or i % 2 == 0: add(kick(), t, .50 * lvl)
        if not four and i % 4 == 2: add(kick(), t + .25, .30 * lvl)
        if i % 2: add(clap(), t, .24 * lvl, 0, .2); add(snare(), t, .16 * lvl, .05, .15)
        if hats:
            for q in (0, .125, .25, .375): add(shake(1. if q == .25 else .45), t + q - .010, .055 * lvl, -.3, .06)
            add(tamb(), t + .25, .030 * lvl, .4, .1)
def bassline(a, b, g=.26):
    for i in range(int(round((b - a) * 4))):
        t = a + i * .25
        if STOP - .02 <= t < START - .01 or i % 4 == 1: continue
        r = R[id(ch(t))]; r = r if r >= 38 else r + 12; add(bass(r + (12 if i % 8 == 7 else 0), .22), t, g)
def comp(a, b, g=.055):                                             # off-beat muted strings and a running pluck
    for i in range(int(round((b - a) * 4))):
        t = a + i * .25
        if STOP - .02 <= t < START - .01: continue
        c = ch(t)
        if i % 2: strum(c[1:], t, g * 1.05, .22, i % 4 == 3)
        add(saw(c[(0, 2, 4, 2, 3, 1, 4, 2)[i % 8]] + 12, .3), t, g * .8, .45 * (-1) ** i, .25)
def tune(a, b, g=1., wh=False, oct=False):
    t, p = a, None
    while t < b - .01:
        c = ch(t); e = min([x for x, _ in CH if x > t + .01] + [t + 2]); e = min(e, t + 2, b)
        for k, m in MEL[c]:
            u = t + k * .5
            if u >= e - .01 or STOP - .05 <= u < START - .01: continue
            add(glock(m), u, .080 * g, .2, .35); add(marimba(m - 12), u, .15 * g, -.2, .15); add(saw(m, .35, 4), u, .085 * g, .05, .2)
            if oct: add(glock(m + 12, .7), u, .026 * g, .5, .5); add(saw(m - 12, .35, 4), u, .07 * g, -.1, .15)
            if wh: add(whistle(m, .21 if k % 1 or k != 2 else .42, p), u, .060 * g, -.05, .3); p = m
        t = e
def pads(a, b, g=.03, br=8.):
    q = [x for x, _ in CH if a <= x < b] + [b]; q = q if q[0] == a else [a] + q
    for x, y in zip(q, q[1:]):
        y = min(y, STOP) if x < STOP else y
        for m in ch(x): add(pad(m, y - x, .08, .2, br), x, g, 0, .3)
fx = lambda x, t, g, pan=0., send=.2: add(x, t, g, pan, send, 'fx')

# 0-6: the remote wakes up
for m, g in ((41, .05), (53, .045), (60, .035), (65, .030)): add(pad(m, 5.6, 1.6, .3, 5., .6), 0, g, 0, .4)
fx(riser(.9, 120, 900), .15, .05); fx(bell(77, 2.), fr(16), .05, -.3, .7); fx(bell(84, 2.), fr(24), .04, .3, .7)
for i, m in enumerate((65, 69, 72, 77, 81, 84)): t = 1.5 + i * .25; fx(click(1300 + 90 * i), t - .01, .30, -.25 if i % 2 == 0 else .25, .25); add(glock(m + 12), t, .10, -.2 + .08 * i, .5); add(marimba(m), t, .17, 0, .3); add(saw(m, .4, 3), t, .09, 0, .3)
for t in (2.98, 3.18): fx(click(900, 90), t, .22, 0, .3)
add(boom(), 3.25, .30, 0, .3); add(stab(F_, .7), 3.25, .11, 0, .4)
for i, m in enumerate((77, 81, 84, 89)): add(glock(m), 3.27 + i * .05, .06, 0, .5)
for t in np.arange(3.5, 5.6, .5): add(kick(), t, .30); add(shake(.8), t + .25, .06, -.3, .1); add(bass(41, .3), t, .18)
for i, m in enumerate((77, 79, 81, 84)): add(saw(m, .3, 4), 4. + i * .25 + (i > 2) * .0, .08, 0, .3); add(marimba(m - 12), 4. + i * .25, .12, 0, .2)
fx(riser(1.1), 4.88, .14)
# key presses that open a scene, and the opening itself
for t, op in ((fr(172), 6.), (fr(351), 12.), (fr(1011), 34.), (fr(1131), 38.)):
    fx(click(1500, 105), t - .012, .62, 0, .25); fx(whoosh(.55, 300, 3200), op - .20, .17, 0, .3); add(cym(), op, .085, 0, .2); add(boom(1.2), op, .24, 0, .2)
# 6-17
drums(6, 12); bassline(6, 12); comp(6, 12); tune(6, 12); pads(6, 12, .020)
for r in range(10):
    for c in range(0, 8, 2): t = 6 + (r * 6 - 5 + c * 1.3 + 4) / 30; fx(pulse(77 + [0, 2, 4, 7, 9, 12, 14, 16, 19, 21][r] - 12, .12), max(t, 6.02), .050, -.5 + c / 7, .2)
add(boom(), fr(180 + 92), .20); fx(whoosh(.6, 200, 1800), fr(180 + 78), .10)
drums(12, 17); bassline(12, 17); comp(12, 17, .06); tune(12, 17, 1., True); pads(12, 17, .024)
fx(whoosh(1.3, 200, 1500), 12.9, .08); add(boom(), fr(360 + 62), .26, 0, .2); add(stab(Am, .5), 14.5, .06, 0, .3)
# 17-24: around the world, lighter
fx(whoosh(.7, 250, 3000), 16.62, .16, 0, .3); add(cym(), 17, .07, 0, .2); pads(17, 24, .040, 9.)
for t in np.arange(17, 23.9, .5):
    i = int(round((t - 17) * 2)); add(kick(), t, .34 if i % 2 == 0 else .0); add(shake(.9), t + .25, .06, -.3, .1); add(shake(.4), t, .05, .3, .1); add(bass(max(R[id(ch(t))], 38), .4), t, .17)
    if i % 2: add(snap(), t, .17, .25, .3)
for i in range(28): t = 17 + i * .25; add(saw(ch(t)[(0, 2, 4, 3)[i % 4]] + 12, .4, 2.6), t, .050, .6 * np.sin(i * .8), .4)
for i, (f, m) in enumerate(zip((8, 34, 60, 86, 112, 142, 166), (77, 81, 84, 86, 89, 93, 96))):
    t = 17 + fr(f); add(bell(m, 2.2), t, .085, -.5 + i / 6, .7); add(glock(m), t, .13, -.5 + i / 6, .5); add(marimba(m - 12), t, .20, 0, .2); fx(sweep(.8, 500, 1800, .3), t, .035, 0, .5)
drums(23, 24, .6); fx(riser(1.), 22.98, .12)
# 24-34: the cabin
fx(whoosh(.6, 250, 3000), 23.7, .15, 0, .3); add(cym(), 24, .08, 0, .2); add(boom(1.2), 24, .24)
drums(24, 34, 1.); bassline(24, 34, .28); comp(24, 34, .062); tune(26, 34, .95, True); pads(24, 34, .022)
fx(motor(2.1), 24.1, .035, 0, .2); fx(click(700, 80), 26.05, .22, 0, .2)
for t in (26, 27.5, 29, 30.5, 32): x = sweep(.62, 300, 2400, .5); fx(x, t - .31, .23, np.linspace(.8, -.8, len(x)), .25); add(kick(), t, .3)
t = T(2.2); fx(filt(nz(len(t)), 'band', [250, 1400]) * np.sin(np.pi * t / 2.2) ** 2, 30.4, .055, 0, .2)
x = filt(nz(int(1.5 * SR)), 'band', [180, 900]) * np.sin(np.pi * np.linspace(0, 1, int(1.5 * SR))) ** 2; fx(x, 26., .12, np.linspace(-.9, .7, len(x)), .2)
# 34-38: hoist
drums(34, 37, .9, True); bassline(34, 37, .28); comp(34, 37, .045); pads(34, 38, .030); fx(motor(1.55), 33.98, .11, 0, .15); fx(click(500, 70), 35.46, .30, 0, .2)
for k in range(26): fx(pulse(65 + k, .06), 34 + (32 + k * .8) / 30, .060, -.5 + k / 26, .1)
add(stab(Bb, .6), 34 + fr(44), .09, 0, .3); add(boom(), 34 + fr(44), .22)
for i in range(16): add(snare(), 37 + i / 16, .05 + .012 * i, 0, .1)
for i in range(4): add(kick(), 37 + i * .25, .32)
fx(riser(1.4), 36.6, .16)
# 38-44.7: the people, full band
drums(38, 44.7, 1.05); bassline(38, 44.7, .30); comp(38, 44.7, .066); tune(38, 44.7, 1.05, True, True); pads(38, 44.7, .032, 10.)
for t in (38.33, fr(1140 + 74), fr(1140 + 118)): fx(click(1400, 110), t, .38, 0, .25); add(stab(ch(t), .3), round(t * 4) / 4, .07, 0, .3)
fx(whoosh(.6), fr(1320) - .3, .12)
# STOP / dark / START
q = click(800, 70); fx(q, STOP - .012, .95, 0, .5); add(boom(.9), STOP, .30, 0, .5)
t = T(.42); ph = TAU * np.cumsum(330 * np.exp(-t * 6) + 30) / SR; fx((np.sin(ph) + .4 * np.sin(2 * ph)) * np.clip(1 - t / .42, 0, 1) ** 1.5, STOP, .13, 0, .3)
for f in (358,): t = T(1.); fx((np.sin(TAU * hz(53) * t) + .5 * np.sin(TAU * hz(60) * t)) * np.sin(np.pi * t) ** 2, 44 + fr(f - 300) - .5, .10, 0, .5)
fx(riser(.8, 200, 5000), START - .80, .14); fx(click(1700, 110), START - .012, .85, 0, .4)
OUT_ = [(0, 4, F_), (4, 8, Bb), (8, 11, C_)]; o = lambda k: START + k * .5
add(boom(2.4), START, .46, 0, .3); add(cym(2.6), START, .15, 0, .3)
for a, b, c in OUT_:
    for m in c: add(pad(m, (b - a) * .5, .03, .2, 11), o(a), .046, 0, .35)
    add(stab(c, .5), o(a), .10, 0, .3)
    for k in range(a, b):
        add(kick(), o(k), .5 if k % 2 == 0 else .22); strum(c, o(k), .075, .45); strum(c[1:], o(k + .5), .06, .3, True); add(bass(max(R[id(c)], 38), .3), o(k), .28); add(bass(max(R[id(c)], 38) + 12, .2), o(k + .5), .15)
        if k % 2: add(clap(), o(k), .28, 0, .25); add(tamb(), o(k), .05, .35, .15)
        for q in (0, .25, .5, .75): add(shake(1. if q == .5 else .45), o(k + q) - .01, .055, -.3, .08)
p = None
for k, m, d in ((0, 89, 1), (1, 88, .5), (1.5, 86, .5), (2, 84, 1), (3, 81, .5), (3.5, 84, .5), (4, 86, 1), (5, 84, .5), (5.5, 82, .5), (6, 81, 1), (7, 82, .5), (7.5, 84, .5), (8, 84, .5), (8.5, 86, .5), (9, 88, .5), (9.5, 91, .5), (10, 88, .5), (10.5, 91, .5)):
    add(glock(m), o(k), .10, .2, .4); add(marimba(m - 12), o(k), .16, -.2, .2); add(saw(m, .4, 4), o(k), .09, 0, .25); add(whistle(m, d * .43, p), o(k), .075, -.05, .35); p = m
fx(riser(.9, 400, 7000), LOGO - .9, .10)
def hit(t, g, d):
    strum((53,) + F_, t, .13 * g, d); add(bass(41, min(d, .9)), t, .32 * g); add(kick(), t, .52 * g); add(clap(), t, .30 * g, 0, .3); add(cym(2.4), t, .09 * g, 0, .3); add(stab(F_, d * .6), t, .09 * g, 0, .3)
    for m in F_: add(pad(m, d, .03, d * .6, 10), t, .042 * g, 0, .45)
    for i, m in enumerate((84, 89, 93, 96)): add(glock(m, 1.4), t + .02 * i, .080 * g, -.3 + .2 * i, .55)
hit(LOGO, 1., 1.6)
for i, m in enumerate((96, 93, 89, 93, 96, 101)): add(bell(m, 1.8), fr(1440 + 142) + i * .09, .030, -.5 + .2 * i, .7)
for k, m in ((1.5, 81), (2., 84), (2.5, 86), (3., 88)): add(glock(m), LOGO + k * .5, .09, 0, .4); add(marimba(m - 12), LOGO + k * .5, .15, 0, .2); add(whistle(m, .20), LOGO + k * .5, .055, 0, .3); add(kick(), LOGO + k * .5, .2)
hit(LOGO + 2., 1.05, 1.5); add(whistle(89, .9, 88), LOGO + 2., .075, 0, .45); add(bell(101, 1.8), LOGO + 2.05, .035, .3, .7)
fx(whoosh(.5, 300, 1800), fr(1440 + 128) - .1, .05)

# ---------------------------------------------------------------- mix
tt = np.arange(N) / SR; q = T(2.2); ir = np.stack([filt(nz(len(q)), 'band', [220, 2600], 1) * np.exp(-q / .46) + .7 * filt(nz(len(q)), 'band', [2600, 8000], 1) * np.exp(-q / .24) for _ in (0, 1)], 1)
ir *= np.minimum(1, q / .012)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); ir = np.vstack([np.zeros((int(.014 * SR), 2)), ir])
dry = 1 - np.clip((tt - STOP) / .02, 0, 1) * (tt < START - .02)                                               # the whole band is cut by STOP
wet = np.stack([fftconvolve(bus['verb'][:, c], ir[:, c])[:N] for c in (0, 1)], 1); music = bus['mus'] * dry[:, None] + wet * .34
music = music - .42 * filt(music, 'low', 140, 1) + .45 * filt(music, 'high', 2400, 1)
ride = np.interp(tt, [0, 5.9, 6, 17, 17.2, 23.8, 24, 37.9, 38, STOP, START, 56], [1.25, 1.25, 1, 1, 1.12, 1.12, 1, 1, 1.04, 1.04, 1.04, 1.04]); fade = np.where(tt < 54.9, 1., np.cos(np.pi / 2 * np.clip((tt - 54.9) / 1.05, 0, 1)) ** 2) * np.minimum(1, tt / .02)
def lufs(x):
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    p = np.array([(y[i:i + 19200] ** 2).mean(0).sum() for i in range(0, N - 19199, 4800)]); L = lambda v: -.691 + 10 * np.log10(v + 1e-15); p = p[L(p) > -70]; return L(p[L(p) > L(p.mean()) - 10].mean())
gain = 10 ** ((TARGET - lufs(music * ride[:, None])) / 20); soft = .46 / gain; bus['fx'] *= 1.7; bus['fx'] = soft * np.tanh(bus['fx'] / soft); mix = filt(music * ride[:, None] + bus['fx'], 'high', 30) * fade[:, None]
def limit(x):
    c = 10 ** (PEAK / 20); pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); g = np.minimum(1, c / np.maximum(pk, 1e-9)); w = np.hanning(1923)[1:-1]; g = np.convolve(np.pad(minimum_filter1d(g, 1921), 960, mode='edge'), w / w.sum(), 'valid'); return x * g[:, None], g
for _ in range(4): out, gr = limit(mix * gain); gain *= 10 ** ((TARGET - lufs(out)) / 20)
out, gr = limit(mix * gain); out[0] = out[-1] = 0; assert out.shape == (N, 2) and np.isfinite(out).all() and np.abs(out).max() < .99
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(out * 32767).astype('<i2').tobytes())
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); s = lambda x, a, b: db(x[int(a * SR):int(b * SR)])
print(f'LUFS {lufs(out):.2f}  limiter max {20 * np.log10(gr.min()):.1f} dB, time over 3 dB {100 * (gr < .708).mean():.1f}%  L/R {db(out[:, 0]) - db(out[:, 1]):+.2f}')
for a, b in ((0, 1.4), (1.4, 3.2), (3.2, 6), (6, 12), (12, 17), (17, 24), (24, 34), (34, 38), (38, 44.7), (44.75, 45.1), (45.2, 45.6), (46.4, 48.4), (48.4, 51.9), (51.9, 53.9), (53.9, 55), (55.8, 56)): print(f'{a:5.1f}-{b:4.1f} total {s(out, a, b):6.1f}  band {s(music * ride[:, None] * gain, a, b):6.1f}  fx {s(bus["fx"] * gain, a, b):6.1f}')
