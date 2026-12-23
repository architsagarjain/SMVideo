"""Original 30 s soundtrack + sound design for the Aerial Infra year in review (no samples, all synthesised).
Usage: python3 tools/music.py out.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; DUR = 30.0; N = int(SR * DUR)
BPM = 120; BEAT = 60 / BPM; BAR = 4 * BEAT
FPS = 30
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def add(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    s = sig[: j - i] * g
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); R[i:j] += s * np.sqrt(0.5 * (1 + pan))

def env(n, a=0.005, d=0.3, s=0.0, r=0.05, hold=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4)))
    if hold is not None: e *= np.clip((hold + r - t) / r, 0, 1)
    return e

def lp(x, fc, o=2): return sosfilt(butter(o, min(fc, SR / 2 - 100) / (SR / 2), 'low', output='sos'), x)
def hp(x, fc, o=2): return sosfilt(butter(o, fc / (SR / 2), 'high', output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)
def note(m): return 440 * 2 ** ((m - 69) / 12)

def saw(f, n, det=0.0):
    t = np.arange(n) / SR; out = np.zeros(n)
    for d in (-det, 0, det):
        ph = (t * f * (1 + d)) % 1; out += 2 * ph - 1
    return out / 3

# ---------------- timeline (s): scene cuts from the video
CUTS = [96, 180, 282, 372, 486, 585, 675, 780]
cut_t = [c / FPS for c in CUTS]
GROOVE_IN, BREAK_AT, FINALE = cut_t[0], 25.0, cut_t[-1]

# chords: Bm  G  D  A  (vi IV I V in D major)
CH = [[47, 54, 59, 62, 66], [43, 50, 55, 59, 62], [50, 57, 62, 66, 69], [45, 52, 57, 61, 64]]
ROOT = [35, 31, 38, 33]

# ---------------- pad (whole piece, swelling)
for b in range(int(DUR / BAR) + 1):
    t0 = b * BAR; n = int(BAR * SR * 1.15)
    ch = CH[b % 4]
    sig = sum(saw(note(m), n, 0.004) for m in ch) / len(ch)
    sig = lp(sig, 1400 if t0 < GROOVE_IN else 2600)
    e = np.minimum(1, np.arange(n) / (0.35 * SR)) * np.clip((n - np.arange(n)) / (0.4 * SR), 0, 1)
    g = 0.16 if t0 < GROOVE_IN else 0.13
    if BREAK_AT - 0.1 <= t0 < FINALE: g = 0.18
    add(sig * e, t0, -0.3, g); add(lp(sig, 900) * e, t0 + 0.012, 0.3, g)

# ---------------- pluck arpeggio (16ths), filter opening over the intro
for k in range(int(DUR / (BEAT / 4))):
    t = k * BEAT / 4
    if t >= FINALE: break
    if BREAK_AT <= t < FINALE: continue
    b = int(t // BAR); ch = CH[b % 4]
    m = ch[[0, 2, 4, 3, 1, 2, 4, 2][k % 8]] + 12
    n = int(0.28 * SR); tt = np.arange(n) / SR
    s = (np.sign(np.sin(2 * np.pi * note(m) * tt)) * 0.5 + np.sin(2 * np.pi * note(m) * tt)) * env(n, 0.002, 0.11)
    cutoff = 900 + 3200 * min(1, t / GROOVE_IN) if t < GROOVE_IN else 4200
    add(lp(s, cutoff), t, 0.45 if k % 2 else -0.45, 0.09)

# ---------------- drums (groove section)
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.16) + 0.25 * np.sin(2 * np.pi * 50 * t) * env(n, 0.001, 0.25)
def clap():
    n = int(0.25 * SR); x = bp(rng.standard_normal(n), 900, 4200)
    e = sum(env(n, 0.0005, 0.01) * (np.arange(n) >= int(o * SR)) for o in (0, 0.009, 0.018)) + 0.6 * env(n, 0.003, 0.09)
    return x * e
def hat(open_=False):
    n = int((0.22 if open_ else 0.05) * SR); return hp(rng.standard_normal(n), 7000) * env(n, 0.0005, 0.08 if open_ else 0.018)
K, CL = kick(), clap()
t = GROOVE_IN
while t < BREAK_AT - 1e-6:
    bt = round((t - GROOVE_IN) / BEAT)
    add(K, t, 0, 0.62)
    if bt % 2 == 1: add(CL, t, 0.05, 0.28)
    add(hat(bt % 4 == 3), t + BEAT / 2, 0.25, 0.10)
    add(hat(), t + BEAT / 4, -0.25, 0.05); add(hat(), t + 3 * BEAT / 4, -0.25, 0.05)
    t += BEAT

# ---------------- bass (offbeat 8ths, root of the chord)
t = GROOVE_IN
while t < BREAK_AT - 1e-6:
    b = int(t // BAR); f0 = note(ROOT[b % 4])
    n = int(0.22 * SR); tt = np.arange(n) / SR
    s = lp(saw(f0, n, 0.003) + 0.6 * np.sin(2 * np.pi * f0 * tt), 520) * env(n, 0.004, 0.14)
    add(s, t + BEAT / 2, 0, 0.34)
    t += BEAT

# ---------------- risers into the groove and into the finale
def riser(d, f0=300, f1=5000):
    n = int(d * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n); out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        fc = f0 * (f1 / f0) ** (i / n); out[i:i + seg] = bp(x[i:i + seg + 512], fc * 0.7, min(fc * 1.4, 18000))[: len(out[i:i + seg])]
    return out * (tt / d) ** 2
add(riser(2.2), GROOVE_IN - 2.2, 0, 0.22)
add(riser(FINALE - BREAK_AT), BREAK_AT, 0, 0.30)
# tonal swell during the break: rising octave sine sweep
n = int((FINALE - BREAK_AT) * SR); tt = np.arange(n) / SR
fsw = note(62) * 2 ** (tt / (FINALE - BREAK_AT))
add(np.sin(2 * np.pi * np.cumsum(fsw) / SR) * (tt / tt[-1]) ** 2, BREAK_AT, 0, 0.06)

# ---------------- whooshes on every climb cut (ends right on the cut)
def whoosh(d=0.45):
    n = int(d * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n); out = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        fc = 500 + 5000 * (i / n) ** 1.5; out[i:i + seg] = bp(x[i:i + seg + 256], fc * 0.6, fc * 1.6)[: len(out[i:i + seg])]
    return out * np.sin(np.pi * tt / d) ** 2
for c in cut_t:
    add(whoosh(), c - 0.38, rng.uniform(-0.4, 0.4), 0.22)

# ---------------- impacts: sub drop + bright hit
def impact(big=1.0):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-tt / 0.08)) / SR) * env(n, 0.001, 0.5)
    hit = hp(rng.standard_normal(n), 2500) * env(n, 0.001, 0.12)
    return sub * 0.9 + hit * 0.25 * big
add(impact(0.6), GROOVE_IN, 0, 0.5)
add(impact(1.0), FINALE, 0, 0.6)
THANK = (770 + 50) / FPS
add(impact(0.8), THANK, 0, 0.45)

# ---------------- pops: map pins, cards, stars; bells on the finale
def pop(f=900):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-tt / 0.012))) / SR) * env(n, 0.001, 0.05)
def bell(m, d=2.4):
    n = int(d * SR); tt = np.arange(n) / SR; f = note(m)
    return sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt / (d / (1 + k))) for a, k in ((1, 1), (0.4, 2.76), (0.25, 5.4))) * env(n, 0.002, 9)
map_seq = 372 - 10
for i, at in enumerate((30, 44, 56, 68)): add(pop(700 + 120 * i), (map_seq + at) / FPS, (-0.3, 0.3, 0.2, -0.2)[i], 0.25)
cards_seq = 486 - 10
for i in range(7): add(pop(420 + 30 * i), (cards_seq + 4 + i * 5 + 4) / FPS, rng.uniform(-0.5, 0.5), 0.14)
fleet_seq = 180 - 10
for i in range(2): add(impact(0.3)[: int(0.4 * SR)], (fleet_seq + 40 + i * 7 + 8) / FPS, (-0.2, 0.2)[i], 0.35)
fin_seq = 780 - 10
for i, m in enumerate((74, 78, 81, 83, 86)): add(bell(m), (fin_seq + 4 + i * 5 + 3) / FPS, (-0.4, -0.2, 0, 0.2, 0.4)[i], 0.08)
for m, d in ((62, 0), (66, 0.05), (69, 0.1), (74, 0.15)): add(bell(m, 3.5), THANK + d, 0, 0.07)

# ---------------- finale chord (D major) ringing out to the end
n = N - int(FINALE * SR); tt = np.arange(n) / SR
fin = sum(saw(note(m), n, 0.005) for m in (38, 50, 57, 62, 66, 69)) / 6
fin = lp(fin, 2200) * np.minimum(1, tt / 0.05) * np.exp(-tt / 3.0)
add(fin, FINALE, -0.2, 0.22); add(lp(fin, 1500), FINALE + 0.015, 0.2, 0.22)

# ---------------- mix: plate reverb, glue, fade
ir_n = int(1.8 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR / 0.45)
ir = lp(ir, 6000)
wetL = fftconvolve(L, ir)[:N]; wetR = fftconvolve(R, ir[::-1].copy())[:N]
L2 = L + 0.012 * wetL; R2 = R + 0.012 * wetR
mix = np.stack([L2, R2], 1)
mix = np.tanh(mix * 1.4) / 1.4
fade = np.ones(N); fl = int(1.2 * SR); fade[-fl:] = np.linspace(1, 0, fl) ** 1.5
mix *= fade[:, None]; mix[: int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]
mix = mix / np.abs(mix).max() * 0.89
import wave
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1], f'{DUR}s')
