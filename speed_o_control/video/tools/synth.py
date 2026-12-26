"""Synthesised instruments (48 kHz stereo buses)."""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter, resample_poly
from scipy.ndimage import minimum_filter1d
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'output', 'film_music.wav')
SR = 48000; N = 56 * 48000; TARGET, PEAK = -14.0, -1.8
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

