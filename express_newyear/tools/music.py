"""Soundtrack for the 15.0 s Express Cranes New Year film. Fully synthesised: felt piano, strings pad, bells, paper sounds on picture.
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

# ---------------------------------------------------------------- score, D major. The beat eases from .6925 s to .65 s so every cut is a downbeat
B1, B2, B3 = (7.87 - 2.33) / 8, (REVEAL - 7.87) / 4, (LOGO - REVEAL) / 4
t0 = 2.33 - 3 * B1                                                  # .2525 s
CH = [(0., 2.33, 38, (57, 62, 64, 66), .030, .5), (2.33, 2.33 + 4 * B1, 35, (54, 62, 66, 69), .036, .6), (2.33 + 4 * B1, 7.87, 43, (55, 62, 66, 71), .046, .8),
      (7.87, 7.87 + 2 * B2, 40, (59, 62, 67, 71, 74), .056, 1.), (7.87 + 2 * B2, 10.34, 45, (57, 62, 64, 69, 76), .062, 1.),
      (REVEAL, REVEAL + 2 * B3, 38, (57, 62, 66, 69, 74, 78), .092, 1.5), (REVEAL + 2 * B3, REVEAL + 3 * B3, 43, (59, 62, 67, 71, 74, 79), .086, 1.5), (REVEAL + 3 * B3, LOGO, 45, (57, 61, 64, 69, 73, 76), .086, 1.4),
      (LOGO, 14.0, 38, (57, 62, 66, 69, 74, 78), .080, 1.2)]
for a, b, r, ch, g, br in CH:
    big = a >= REVEAL - .01; att = {0.: .9, REVEAL: .05, LOGO: .06}.get(a, .32 if not big else .12); rel = .95 if a == LOGO else .22 if b == 10.34 else .55; early = .10 if att == .32 else 0
    for m in ch: add(pad(m, b - a + early, att, rel, 5 + 4 * br, .35 if 2 < a < 10 else 0), a - early, g * (.7 if m > 72 else 1), 0, .45)
    add(pad(r + (12 if r < 40 else 0), b - a + early, att, rel, 2.2), a - early, g * 1.25, 0, .15)
    if big: add(low(r, b - a + (1.1 if a == LOGO else .45), .9), a, .15 if a == REVEAL else .13, 0, .1)
# melody: the small opening motif returns, complete, at the reveal
for t, m, v in [(t0, 78, .8), (t0 + B1, 81, .7), (t0 + 2 * B1, 76, .65), (2.33, 74, .8), (2.33 + 2 * B1, 78, .7), (2.33 + 3 * B1, 76, .6), (2.33 + 4 * B1, 74, .8), (2.33 + 6 * B1, 78, .75), (2.33 + 7 * B1, 81, .8),
                (7.87, 83, .95), (7.87 + B2, 79, .75), (7.87 + 2 * B2, 81, .85), (7.87 + 3 * B2, 76, .55)]:
    add(felt(m, 2.4, v), t, .125, rng.uniform(-.2, .2), .55); add(felt(m - 12, 2.2, v), t, .06, -.15, .35)
    if t < 2.4: add(bell(m + 12, 1.8, 3.), t, .016, .25, .9)          # a breath of music box over the opening
for k, m in enumerate((78, 81, 83, 85, 86)):
    t = REVEAL + k * B3; g = 1.15 if k in (0, 4) else 1.
    add(felt(m, 2.2, g), t, .15, 0, .5); add(felt(m - 12, 2.2, g), t, .11, -.2, .4); add(bell(m, 2.4), t, .055 * g, .2, .8)
# arpeggio: quiet, off the melody
def arp(a, beat, nb, ch, g):
    for i in range(nb * 2):
        m = sorted(ch)[[0, 2, 1, 3][i % 4] % len(ch)] + (12 if i % 4 == 3 else 0); add(felt(m, 1.2, .75 + .25 * (i % 2 == 0)), a + i * beat / 2, g, .45 if i % 2 else -.45, .5)
arp(2.33, B1, 4, (59, 62, 66, 69), .035); arp(2.33 + 4 * B1, B1, 4, (59, 62, 66, 67), .046); arp(7.87, B2, 2, (59, 62, 67, 71), .055); arp(7.87 + 2 * B2, B2, 1, (57, 62, 64, 69), .055)
arp(REVEAL, B3, 2, (62, 66, 69, 74), .065); arp(REVEAL + 2 * B3, B3, 1, (62, 67, 71, 74), .065); arp(REVEAL + 3 * B3, B3, 1, (61, 64, 69, 73), .06)
# pulse
for i in range(8): add(pulse(47 if i < 4 else 43), 2.33 + i * B1, .045 + .010 * i, 0, .05)
for i in range(3): add(pulse(40 if i < 2 else 45), 7.87 + i * B2, .13, 0, .05)
for i in range(4):
    r = (38, 38, 43, 45)[i]
    for o, g in ((0, .17), (.5, .09), (.75, .07)): add(pulse(r + 12 if o else r, .45), REVEAL + (i + o) * B3, g, 0, .06)
    for o in (.5, 1.): add(shaker(), REVEAL + (i + o) * B3 - .06, .011, .3, .3)
# reveal: warm low hit, rolled bells, air
add(low(38, 2.6, .8), REVEAL, .17, 0, .15); add(low(50, 2.2, .7), REVEAL, .10, 0, .2)
for i, m in enumerate((74, 81, 86, 90, 93)): add(bell(m, 3.2), REVEAL + i * .028, .060 - .007 * i, -.5 + .25 * i, .9)
add(sweep(1.3, 5200, 2400, .06), REVEAL - .05, .020, 0, .5)
# letters: one rising D pentatonic line shared by both words
Lt = sorted([(t, -.35) for t in (11.93, 12.03, 12.13, 12.23, 12.33)] + [(t, .35) for t in (12.27, 12.37, 12.47, 12.67, 12.77, 12.87, 12.97)])
for i, ((t, p), m) in enumerate(zip(Lt, (69, 71, 74, 76, 78, 81, 83, 86, 88, 90, 93, 95))): add(bell(m, 1.7, 3.2), t, .036 - .0011 * i, p + .03 * (i - 5), .7)
# logo: gentle resolved accent
for i, m in enumerate((74, 78, 81, 86, 93)): add(bell(m, 1.75, 2.), LOGO + i * .035, .040 - .004 * i, -.4 + .2 * i, .8)
# text line at 5.40
for i, m in enumerate((86, 90, 93, 98)): add(bell(m, 1.6, 3.5), 5.40 + i * .055, .024 - .003 * i, -.3 + .2 * i, .9)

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
music = bus['mus'] * breath[:, None] + wet * .62 * breath[:, None]
ride = np.interp(tt, [0, 2.2, 5.1, 7.8, 10.5, REVEAL, 15], [1.35, 1.35, 1.25, 1.1, 1.0, 1.0, 1.0])
fade = np.where(tt < 14.0, 1., np.cos(np.pi / 2 * np.clip((tt - 14.0) / .96, 0, 1)) ** 2) * np.minimum(1, tt / .01);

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
