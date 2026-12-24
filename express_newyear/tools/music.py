"""Soundtrack for the 15.0 s Express Cranes New Year film. Fully synthesised: an upbeat tune (ukulele, glockenspiel, whistle, claps, bouncy bass) with paper sounds on picture.
Run: OMP_NUM_THREADS=1 .work/bl/bin/python tools/music.py   ->  output/music.wav (48 kHz stereo 16-bit, 720000 samples)"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter, resample_poly
from scipy.ndimage import minimum_filter1d
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'output', 'music.wav')
SR = 48000; N = 720000; TARGET, PEAK = -14.0, -1.8; REVEAL, LOGO = 10.60, 13.20
rng = np.random.default_rng(2027); TAU = 2 * np.pi
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
nz = lambda n: rng.standard_normal(n)
filt = lambda x, k, fc, o=2: sosfilt(butter(o, np.array(fc) / (SR / 2), k, output='sos'), x, axis=0)
bus = {k: np.zeros((N, 2)) for k in ('mus', 'fx', 'verb')}

def add(x, t, g=1., pan=0., send=0., to='mus'):
    """mono (pan may be a number or a per-sample curve) or stereo x, placed at t seconds"""
    i = int(round(t * SR))
    if x.ndim == 1: x = np.stack([x * np.sqrt(.5 * (1 - pan)), x * np.sqrt(.5 * (1 + pan))], 1)
    if i < 0: x, i = x[-i:], 0
    x = x[:N - i] * g; bus[to][i:i + len(x)] += x
    if send: bus['verb'][i:i + len(x)] += x * send

# ---------------------------------------------------------------- instruments
def pad(m, d, att=.5, rel=.6, bright=6., rise=0.):
    """strings-like: band-limited detuned partials, stereo; bright = partial roll-off, rise = swell over the note"""
    t = T(d + rel); f = hz(m); o = np.zeros((len(t), 2)); vib = .0022 * np.sin(TAU * 4.8 * t + rng.random() * 6) * np.minimum(1, t / 1.) / (TAU * 4.8)
    for det, c in ((-.0045, 0), (-.0015, 1), (.002, 0), (.005, 1)):
        ph = TAU * f * (1 + det) * (t + vib)
        o[:, c] += sum(np.sin(k * ph + rng.random() * 6) / k * np.exp(-k * f / (bright * 260)) for k in range(1, 13) if k * f < 9000)
    a = np.sin(np.pi / 2 * np.minimum(1, t / att)) ** 2 * np.cos(np.pi / 2 * np.clip((t - d) / rel, 0, 1)) ** 2 * (1 - rise + rise * np.clip(t / d, 0, 1) ** 1.6)
    return o * a[:, None] * .5
def felt(m, d=2.4, v=1.):
    """felt piano: soft hammer, two slightly detuned strings, dark partials"""
    t = T(d); f = hz(m); x = np.zeros(len(t))
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk > 8000: break
        e = .75 * np.exp(-t * (1.7 + .75 * k) * (f / 440) ** .35) + .25 * np.exp(-t * (.7 + .3 * k)); x += (.42 ** (k - 1)) * e * (np.sin(TAU * fk * t) + .6 * np.sin(TAU * fk * 1.0009 * t + .4))
    x += filt(nz(len(t)), 'band', [180, 900]) * np.exp(-t / .018) * .22
    return x * (1 - np.exp(-t / .004)) * np.clip((d - t) / .25, 0, 1) * v
def bell(m, d=3., dec=1.5):
    t = T(d); f = hz(m); return sum(q * np.sin(TAU * f * r * t) * np.exp(-t * e * dec / 1.5) for q, r, e in ((1, 1, 1.5), (.22, 2.005, 2.8), (.09, 3.01, 5.), (.05, 5.4, 11))) * (1 - np.exp(-t / .0025)) * np.clip((d - t) / .2, 0, 1)
def pulse(m, d=.5):                                                 # soft low heartbeat
    t = T(d); f = hz(m); return (np.sin(TAU * f * t) + .35 * np.sin(2 * TAU * f * t) + .1 * np.sin(3 * TAU * f * t)) * (1 - np.exp(-t / .008)) * np.exp(-t / .15) * np.clip((d - t) / .08, 0, 1)
def low(m, d, dec=1.1):                                             # warm low note, no pitch drop
    t = T(d); f = hz(m); return (np.sin(TAU * f * t) + .45 * np.sin(2 * TAU * f * t) + .22 * np.sin(3 * TAU * f * t) + .1 * np.sin(4 * TAU * f * t)) * (1 - np.exp(-t / .014)) * np.exp(-t / dec) * np.clip((d - t) / .3, 0, 1)
def shaker(): t = T(.12); return filt(nz(len(t)), 'band', [5000, 11000]) * np.sin(np.pi * np.clip(t / .12, 0, 1)) ** 2
def sweep(d, f0, f1, pk=.6, p=2.):
    n = int(d * SR); H = 1024; x = nz(n + 4 * H); o = np.zeros(n + 4 * H); w = np.hanning(2 * H + 1)[:-1]
    for i in range(0, n + 2 * H, H): c = f0 * (f1 / f0) ** min(1, i / n); o[i:i + 2 * H] += filt(x[i:i + 2 * H], 'band', [c * .7, min(c * 1.5, 18000)], 1) * w
    q = np.arange(n) / n; return o[H:H + n] * np.where(q < pk, np.sin(np.pi / 2 * np.minimum(1, q / pk)) ** p, np.cos(np.pi / 2 * np.clip((q - pk) / max(1 - pk, 1e-3), 0, 1)) ** 2)

# ---------------------------------------------------------------- paper
BANDS = [filt(nz(3 * SR), 'band', b) for b in ([500, 1500], [900, 2600], [1600, 4200], [2600, 6500], [4000, 9500])]
BANDS = [b / b.std() for b in BANDS]
def grains(d, rate, lo=0, hi=5, env=None, size=(.002, .016)):
    """granular paper: many tiny filtered crackles of random size; env maps 0..1 to level"""
    n = int(d * SR); o = np.zeros((n + 2000, 2))
    for _ in range(int(d * rate)):
        q = rng.random(); L = int(rng.uniform(*size) * SR); i = int(q * n); b = BANDS[rng.integers(lo, hi)]; s = rng.integers(0, len(b) - L); a = np.arange(L)
        g = rng.random() ** 2.5 * (env(q) if env else 1); p = rng.uniform(-.45, .45); y = b[s:s + L] * np.minimum(1, a / 24) * np.exp(-a / (L / 4.5)) * g; e = min(L, len(o) - i)
        o[i:i + e, 0] += y[:e] * np.sqrt(.5 * (1 - p)); o[i:i + e, 1] += y[:e] * np.sqrt(.5 * (1 + p))
    return o
def rustle(d, env=lambda q: np.sin(np.pi * q), rate=170):
    x = grains(d, rate, 0, 5, env); t = np.arange(len(x)) / len(x); w = lfilter([.0008], [1, -.9992], np.abs(nz(len(x)))) ; w = np.clip((w - w.min()) / (np.ptp(w) + 1e-9), 0, 1) ** 2
    bed = np.resize(BANDS[2], len(x)) * w * np.array([env(q) for q in np.linspace(0, 1, 200)])[np.minimum(199, (t * 200).astype(int))] * .10
    return (x + bed[:, None]) * 1.35
def crease():                                                       # crisp short fold: tight crackle cluster with a small papery body
    x = grains(.055, 620, 2, 5, lambda q: np.exp(-q * 3), (.0015, .007)); t = np.arange(len(x)) / SR
    return x + (np.resize(BANDS[1][1000:], len(x)) * np.exp(-t / .012) * np.minimum(1, t / .001) * .35)[:, None]
def rip(d=.17): return grains(d, 1300, 2, 5, lambda q: (.35 + .65 * q) * (1 if q < .9 else .5), (.001, .005))
def flap(d=.26):
    t = T(d); q = t / d; return filt(nz(len(t)), 'band', [350, 2200]) * np.sin(np.pi * q ** .6) ** 2 * (.65 + .35 * np.sin(TAU * 27 * t))
def pin(f): t = T(.06); return np.sin(TAU * f * t) * np.exp(-t / .006) * np.minimum(1, t / .0005) + filt(nz(len(t)), 'band', [1800, 5000]) * np.exp(-t / .002) * .4
def thump(d=.4): t = T(d); return (np.sin(TAU * 88 * t) + .4 * np.sin(TAU * 131 * t)) * (1 - np.exp(-t / .005)) * np.exp(-t / .07) + filt(nz(len(t)), 'low', 600) * np.exp(-t / .025) * .3

# ---------------------------------------------------------------- band instruments
def uke(m, d=.9, v=1.):                                             # bright nylon pluck
    t = T(d); f = hz(m); x = sum(np.sin(np.pi * k * .19) / k ** .85 * np.sin(TAU * f * k * np.sqrt(1 + .00012 * k * k) * t) * np.exp(-t * (2.6 + .95 * k)) for k in range(1, 15) if k * f < 12000)
    return (x + filt(nz(len(t)), 'band', [1200, 5000]) * np.exp(-t / .003) * .25) * (1 - np.exp(-t / .0012)) * np.clip((d - t) / .06, 0, 1) * v
def strum(ch, t, g, d=.8, up=False, mute=False):
    for i, m in enumerate(ch[::-1] if up else ch): add(uke(m, .11 if mute else d, 1 - .05 * i), t + i * (.009 if up else .012), g * (.75 if up else 1), -.38 + .10 * i, .10)
def glock(m, d=1.1): t = T(d); f = hz(m); return (np.sin(TAU * f * t) * np.exp(-t * 4.2) + .38 * np.sin(TAU * f * 2.76 * t) * np.exp(-t * 11) + .16 * np.sin(TAU * f * 5.4 * t) * np.exp(-t * 26) * (f * 5.4 < 20000)) * (1 - np.exp(-t / .0008)) * np.clip((d - t) / .1, 0, 1)
def marimba(m, d=.6): t = T(d); f = hz(m); return (np.sin(TAU * f * t) * np.exp(-t * 7) + .30 * np.sin(TAU * f * 3.93 * t) * np.exp(-t * 24) + .1 * np.sin(TAU * f * 9.2 * t) * np.exp(-t * 60)) * (1 - np.exp(-t / .0015)) * np.clip((d - t) / .06, 0, 1)
def whistle(m, d, prev=None):                                       # friendly whistle: gliding sine, light vibrato, a little air
    t = T(d + .07); f = hz(m) * 2 ** (((prev or m) - m) / 12 * np.exp(-t / .016)); ph = TAU * np.cumsum(f * (1 + .006 * np.sin(TAU * 5.6 * t) * np.clip((t - .12) / .15, 0, 1))) / SR
    a = np.minimum(1, t / .022) * np.clip((d + .07 - t) / .07, 0, 1) * (.88 + .12 * np.exp(-t / .1)); return (np.sin(ph) + .07 * np.sin(2 * ph) + filt(nz(len(t)), 'band', [hz(m) * .8, min(hz(m) * 1.4, 9000)]) * .07) * a
def bass(m, d=.4): t = T(d); f = hz(m); return np.tanh(1.5 * (np.sin(TAU * f * t) + .5 * np.sin(2 * TAU * f * t) * np.exp(-t * 6) + .28 * np.sin(3 * TAU * f * t) * np.exp(-t * 11))) * (1 - np.exp(-t / .004)) * np.exp(-t * 2.4) * np.clip((d - t) / .05, 0, 1)
def kick(): t = T(.30); return np.sin(TAU * (54 * t + 80 * .028 * (1 - np.exp(-t / .028)))) * np.exp(-t / .10) * np.minimum(1, t / .001) + filt(nz(len(t)), 'band', [1500, 5000]) * np.exp(-t / .003) * .14
def clap():
    t = T(.24); e = sum(np.exp(-np.maximum(t - q, 0) / (.006 if q < .025 else .055)) * (t >= q) for q in (0, .010, .019, .028)); return np.stack([filt(nz(len(t)), 'band', [900, 3800]) * e * .5 + filt(nz(len(t)), 'band', [2500, 8000]) * e * .18 for _ in (0, 1)], 1)
def snap(): t = T(.10); return (filt(nz(len(t)), 'band', [1700, 3600]) * np.exp(-t / .012) + .5 * np.sin(TAU * 2300 * t) * np.exp(-t / .006)) * np.minimum(1, t / .0006)
def shake(v=1., d=.075): t = T(d); return filt(nz(len(t)), 'high', 6200) * np.sin(np.pi * (t / d) ** .55) ** 2 * v
def tamb(d=.22): t = T(d); return (filt(nz(len(t)), 'high', 7500) * .6 + sum(np.sin(TAU * f * t + f) for f in (6100, 7450, 8900, 10300)) * .16) * np.exp(-t / .05) * np.minimum(1, t / .001)
def cym(d=2.): t = T(d); return np.stack([filt(nz(len(t)), 'high', 5200) * (np.exp(-t / .5) * .7 + np.exp(-t / .06) * .5) * np.minimum(1, t / .002) * np.clip((d - t) / .3, 0, 1) for _ in (0, 1)], 1)

# ---------------------------------------------------------------- score: D major, 116 bpm. 16 beats from the city cut to the reveal; the logo lands five beats later
B = (REVEAL - 2.33) / 16; E = (LOGO - REVEAL) / 10; at = lambda k: 2.33 + k * B; rv = lambda e: REVEAL + e * E
D, G, Bm, A, Dh = (62, 66, 69, 74), (59, 62, 67, 71, 79), (59, 62, 66, 71, 78), (61, 64, 69, 73, 76), (62, 66, 69, 74, 78)
# pick-up bar over the calendar: finger snaps and a cheeky plucked line
for k, m in ((-4, 69), (-3.5, 74), (-3, 78), (-2.5, 74), (-2, 81), (-1.5, 78), (-1, 76), (-.5, 73)): add(uke(m, .5), at(k), .17, .15 if k % 1 else -.15, .15); add(marimba(m - 12), at(k), .13, 0, .1)
for k in (-3, -1): add(snap(), at(k), .20, .25, .3)
for k in np.arange(-4, 0, .5): add(shake(.6), at(k) - .02, .035, -.3, .1)
for k in (-4, -2): add(bass(38 if k < -3 else 45, .5), at(k), .16)
# groove
CHB = [(0, 4, D, 38), (4, 8, G, 43), (8, 10.75, Bm, 47), (10.75, 12, G, 43), (12, 15, A, 45)]
chord = lambda k: next((c, r) for a, b, c, r in CHB if a <= k < b)
for a, b, c, r in CHB:
    for m in c: add(pad(m, (b - a) * B, .06, .15, 9), at(a), .020 if a < 8 else .028, 0, .25)
for k in range(15):                                                  # island strum: down, (down) up, up down up
    c, r = chord(k); strum(c, at(k), .080 if k % 2 == 0 else .062, .5)
    c, r = chord(k + .5); strum(c, at(k + .5), .070, .4, True)
    if k % 2: strum(chord(k + .75)[0], at(k + .75), .045, mute=True)
for k in range(15):
    if k % 2 == 0: add(kick(), at(k), .42)
    else: add(clap(), at(k), .26, 0, .22); add(tamb(), at(k), .045, .35, .15)
    if k % 4 == 2: add(kick(), at(k + .5), .30)
    elif k >= 8 and k % 2: add(kick(), at(k), .24)
    for q in (0, .25, .5, .75): add(shake(1. if q == .5 else .45), at(k + q) - .015, .050, -.35, .08)
for k, o in [(k, o) for k in range(0, 15, 2) for o in (0, .75, 1.5)]:                                       # bouncing bass: root, root, fifth
    r = chord(min(k + o, 14.9))[1]; add(bass(r + (7 if o == 1.5 and r < 45 else 0), .34), at(k + o), .24)
MEL = [(0, 78, .5), (.5, 81, .5), (1, 81, .5), (1.5, 83, .5), (2, 81, 1), (3, 78, .5), (3.5, 76, .5), (4, 79, .5), (4.5, 83, .5), (5, 83, .5), (5.5, 86, .5), (6, 83, 1), (7, 81, .5), (7.5, 79, .5),
       (8, 78, .5), (8.5, 81, .5), (9, 83, .5), (9.5, 86, .5), (10, 90, .75), (10.75, 91, .75), (11.5, 86, .5), (12, 85, .5), (12.5, 86, .5), (13, 88, .5), (13.5, 90, .5), (14, 88, .75)]
p = None
for k, m, d in MEL:
    add(glock(m), at(k), .085, .22, .35); add(marimba(m - 12), at(k), .13, -.2, .15); add(uke(m, .6), at(k), .085, .05, .2)
    if k >= 4: add(whistle(m, d * B * .86, p), at(k), .060 if k < 8 else .075, -.05, .3); p = m
for k, m in ((8.75, 74), (9.25, 78), (9.75, 81), (11, 83), (11.25, 79), (12.25, 81), (12.75, 85), (13.25, 88), (13.75, 85)): add(glock(m + 12, .6), at(k), .022, .6, .5)   # sparkles between the notes
for i, k in enumerate(np.arange(14.25, 15.3, .25)): add(clap(), at(k), .09 + .035 * i, 0, .15); add(kick(), at(k), .10 + .03 * i)                                       # little run into the breath
# reveal: the whole band, 3 + 3 + 4
for a, b, c, r in ((0, 3, Dh, 38), (3, 6, G, 43), (6, 10, A, 45)):
    for m in c: add(pad(m, (b - a) * E, .02, .12, 12), rv(a), .050, 0, .3); add(pad(m + 12, (b - a) * E, .02, .12, 9), rv(a), .018, 0, .3)
    add(bass(r, .6), rv(a), .32); add(bass(r + 12, .3), rv(a + 1.5 if b - a == 3 else a + 2), .20); add(kick(), rv(a), .52)
    for e in range(a, b): strum(c, rv(e), .105 if e == a else .072, .5, e % 2 == 1)
for e in range(0, 10):
    if e % 2 == 0: add(clap(), rv(e), .30, 0, .25); add(tamb(), rv(e), .06, .35, .2); add(kick(), rv(e), .30)
    for q in (0, .5): add(shake(.9 if q == 0 else .5), rv(e + q) - .015, .055, -.35, .08)
p = None
for e, m, d in ((0, 90, 1), (1, 88, 1), (2, 90, 1), (3, 91, 1), (4, 90, 1), (5, 86, 1), (6, 88, 1), (7, 85, 1), (8, 88, 1), (9, 90, 1)):
    add(glock(m), rv(e), .115, .2, .4); add(marimba(m - 12), rv(e), .16, -.2, .15); add(uke(m, .6), rv(e), .10, 0, .2); add(whistle(m, d * E * .86, p), rv(e), .090, -.05, .35); add(whistle({90: 86, 91: 88 if e != 3 else 86, 88: 85, 86: 83, 85: 81}[m], d * E * .86), rv(e), .038, .3, .3); p = m
add(cym(), REVEAL, .085, 0, .2); add(low(38, 1.2, .5), REVEAL, .16)
for i, m in enumerate((74, 78, 81, 86, 90, 93)): add(bell(m, 2.2), REVEAL + i * .022, .040, -.5 + .2 * i, .7)
# letters: one rising run shared by both words, light over the band
Lt = sorted([(t, -.35) for t in (11.93, 12.03, 12.13, 12.23, 12.33)] + [(t, .35) for t in (12.27, 12.37, 12.47, 12.67, 12.77, 12.87, 12.97)])
for i, ((t, p), m) in enumerate(zip(Lt, (81, 83, 86, 88, 90, 93, 95, 98, 100, 102, 105, 107))): add(glock(m, .8), t, .026, p + .03 * (i - 5), .5)
# logo and button ending: chord, three steps up, final ta-da
def hit(t, g, d):
    strum((50, 57) + Dh, t, .13 * g, d); add(bass(38, min(d, .9)), t, .32 * g); add(kick(), t, .50 * g); add(clap(), t, .30 * g, 0, .3); add(cym(1.6), t, .06 * g, 0, .2)
    for m in Dh: add(pad(m, d * .6, .02, d * .4, 11), t, .042 * g, 0, .4)
    for i, m in enumerate((86, 90, 93)): add(glock(m, 1.), t + .012 * i, .085 * g, -.2 + .2 * i, .5)
hit(LOGO, .9, .5)
for e, m in ((11, 81), (12, 83), (12.5, 85)): add(glock(m), rv(e), .10, .1, .4); add(marimba(m - 12), rv(e), .15, -.1, .2); add(uke(m, .5), rv(e), .10, 0, .2); add(whistle(m, .11), rv(e), .06, 0, .3)
add(snap(), rv(12), .14, .2, .3); hit(rv(13), 1.05, 1.0); add(whistle(86, .55, 85), rv(13), .080, 0, .45); add(bell(98, 1.2, 3.), rv(13) + .04, .03, .3, .7)
# text line at 5.40
for i, m in enumerate((86, 90, 93, 98)): add(glock(m, .9), 5.40 + i * .05, .030, -.3 + .2 * i, .6)

# ---------------------------------------------------------------- sounds on picture
FX = 2.2                                                            # one knob for all picture sounds
fx = lambda x, t, g, pan=0., send=.2: add(x, t, g * FX, pan, send, 'fx')
fx(rustle(1.27, lambda q: .25 + .75 * q ** 1.3), .20, .075)
fx(pin(2100), 1.37, .05, -.3, .4); fx(pin(2500), 1.40, .05, .3, .4); fx(rip(), 1.40, .10)
x = sweep(.70, 900, 2600, .30); fx(x, 1.42, .10, np.linspace(.1, -.95, len(x)), .3)
fx(sweep(.95, 350, 1700, .45), 2.33 - .40, .11, 0, .4)
for a, b, p in ((2.80, 3.47, -.25), (3.57, 4.13, .25), (4.27, 5.13, 0)): fx(rustle(b - a, lambda q: .3 + .7 * np.sin(np.pi * q)), a, .062); fx(crease(), b - .004, .13, p, .3)
def flaps(ts, g):
    for i, t in enumerate(ts): x = flap(); fx(x, t - .07, g * 1.7, np.linspace(-.3, .3, len(x)) * (1 if i % 2 else -1), .3); fx(rustle(.16, rate=140), t - .03, .035)
flaps(np.arange(5.13, 7.8, .867), .060); flaps(np.arange(7.87, 8.67, .733), .060)
fx(sweep(1.0, 400, 2000, .45), 7.87 - .42, .085, 0, .4)
fx(rustle(.84, lambda q: .4 + .6 * np.sin(np.pi * q)), 8.53, .075)
for t, p in ((8.72, -.3), (8.93, .3), (9.15, -.1)): fx(crease(), t, .085, p, .3)
fx(thump(), 9.33, .16, 0, .25)
fx(sweep(.62, 500, 2200, .75), 9.40, .10, 0, .3); fx(rustle(.52), 9.43, .06)
t = T(.14); fx(filt(nz(len(t)), 'band', [350, 2600]) * np.exp(-t / .016) * np.minimum(1, t / .001), 9.97, .10, 0, .3); fx(crease(), 9.97, .07)
fx(sweep(.73, 260, 3400, .93, 3.), 9.87, .17, 0, .15); fx(rustle(.6, lambda q: .2 + .6 * q), 9.90, .045)
for i in range(6):                                                  # six squares: flutters spread left to right
    p = -.85 + .34 * i; t = 10.87 + i * .11
    for k in range(4): fx(flap(.17), t + k * (.21 - .012 * i), .085 * (1 - .15 * k), np.clip(p + .08 * k, -1, 1), .35)
    fx(crease(), t + .52, .045, 0, .4)
fx(rustle(1.2, rate=120), 10.87, .045)

# ---------------------------------------------------------------- mix: held breath, reverb, master
tt = np.arange(N) / SR
breath = 1 - .85 * np.clip((tt - 10.22) / .28, 0, 1) ** 1.2 * np.clip((REVEAL - tt) / .008, 0, 1)          # music and its room fall away before the reveal
q = T(2.4); ir = np.stack([filt(nz(len(q)), 'band', [220, 2600], 1) * np.exp(-q / .50) + .7 * filt(nz(len(q)), 'band', [2600, 8000], 1) * np.exp(-q / .26) for _ in (0, 1)], 1)
ir *= (np.minimum(1, q / .012))[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); ir = np.vstack([np.zeros((int(.014 * SR), 2)), ir])
wet = np.stack([fftconvolve(bus['verb'][:, c], ir[:, c])[:N] for c in (0, 1)], 1)
music = bus['mus'] * breath[:, None] + wet * .34 * breath[:, None]
music = music - .46 * filt(music, 'low', 150, 1) + .55 * filt(music, 'high', 2200, 1)      # bright, light on its feet
ride = np.interp(tt, [0, 2.2, 5.1, 7.8, 10.5, REVEAL, 15], [1.3, 1.3, 1.0, 1.0, 1.0, 1.0, 1.0])
fade = np.where(tt < 14.35, 1., np.cos(np.pi / 2 * np.clip((tt - 14.35) / .62, 0, 1)) ** 2) * np.minimum(1, tt / .01);

def lufs(x):                                                        # ITU-R BS.1770 at 48 kHz
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    p = np.array([(y[i:i + 19200] ** 2).mean(0).sum() for i in range(0, N - 19199, 4800)]); L = lambda v: -.691 + 10 * np.log10(v + 1e-15)
    p = p[L(p) > -70]; return L(p[L(p) > L(p.mean()) - 10].mean())
gain = 10 ** ((TARGET - lufs(music * ride[:, None])) / 20); soft = .17 / gain
bus['fx'] = soft * np.tanh(bus['fx'] / soft)                          # round off stray paper spikes so they stay soft under the music
mix = filt(music * ride[:, None] + bus['fx'], 'high', 30) * fade[:, None]
def limit(x):                                                       # look-ahead true-peak limiter, 4x oversampled detection
    c = 10 ** (PEAK / 20); pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); g = np.minimum(1, c / np.maximum(pk, 1e-9))
    w = np.hanning(1923)[1:-1]; g = np.convolve(np.pad(minimum_filter1d(g, 1921), 960, mode='edge'), w / w.sum(), 'valid'); return x * g[:, None], g.min()
for _ in range(5): out, gr = limit(mix * gain); gain *= 10 ** ((TARGET - lufs(out)) / 20)
out, gr = limit(mix * gain); out[0] = 0; out[-1] = 0
assert out.shape == (N, 2) and np.isfinite(out).all() and np.abs(out).max() < .99
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(out * 32767).astype('<i2').tobytes())

db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); s = lambda x, a, b: db(x[int(a * SR):int(b * SR)])
print(f'LUFS {lufs(out):.2f}  max limiter reduction {20 * np.log10(gr):.1f} dB  L/R {db(out[:, 0]) - db(out[:, 1]):+.2f} dB')
print('section  total  music  fx')
for a, b in ((0, .2), (.2, 1.4), (1.4, 2.1), (2.1, 3.4), (3.45, 3.52), (3.5, 5.1), (5.12, 5.2), (5.2, 7.8), (7.87, 9.3), (9.3, 10.2), (10.2, 10.45), (10.45, 10.6), (10.6, 10.75), (10.75, 11.9), (11.9, 13.2), (13.2, 14), (14, 14.5), (14.5, 14.9), (14.98, 15)):
    print(f'{a:6.2f}-{b:5.2f} {s(out, a, b):6.1f} {s(music * ride[:, None] * gain, a, b):6.1f} {s(bus["fx"] * gain, a, b):6.1f}')
