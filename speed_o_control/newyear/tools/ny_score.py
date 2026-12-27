"""Soundtrack for the 20.0 s New Year film: "Ramp It Up" (Ahjay Stelino, Mixkit licence, 120 bpm) re-cut on its own bar lines to the picture, plus a few quiet machine sounds.
-> output/ny_music.wav"""
import os, sys, subprocess, wave, numpy as np
sys.path.insert(0, 'video/tools')
import synth; synth.N = N = 20 * 48000; synth.bus = {k: np.zeros((N, 2)) for k in ('mus', 'fx', 'verb')}
from synth import *; from synth import filt, nz, sweep
from scipy.io import wavfile
bus = synth.bus; add = synth.add; TARGET, PEAK = -14., -1.8; tt = np.arange(N) / SR
subprocess.run('ffmpeg -nostdin -loglevel error -y -i assets/music/ramp_it_up_ahjay_stelino_mixkit69.mp3 -ar 48000 -ac 2 .work/track69.wav', shell=True, check=True); tr = wavfile.read('.work/track69.wav')[1].astype(np.float64) / 32768
OFF, PRE, XF = .125, .012, .030                                       # first beat of the track; joins sit just ahead of the beat; crossfade length
def lay(t0, t1, src, g=1., head=XF, tail=XF):
    """track from src (bar-line seconds) at film time t0..t1, equal-power joins"""
    a = max(int((t0 - PRE - head / 2) * SR), 0); b = min(int((t1 - PRE + tail / 2) * SR), N); i = int(round(a + (src - t0 + OFF) * SR)); n = min(b - a, len(tr) - i); q = np.arange(n) / SR; T1 = (b - a) / SR
    w = np.sin(np.pi / 2 * np.clip(q / head, 0, 1)) if a > 0 else np.minimum(q / .3, 1); w = w * np.sin(np.pi / 2 * np.clip((T1 - q) / tail, 0, 1)); bus['mus'][a:a + n] += tr[i:i + n] * w[:, None] * g
lay(0, 3, 77); lay(3, 13, 32); lay(13, 15, 78); lay(15, 17, 94); lay(17, 20, 96)                      # countdown on the riser | five wishes | build | 2027 lights up | last hit on the logo (17.0 s)
# ---- machine sounds: dry, low, few
def click(body=105, d=.2):
    t = T(d); u = np.maximum(t - .06, 0); return filt(nz(len(t)), 'band', [700, 4200]) * np.exp(-t / .005) * .7 + np.sin(TAU * body * t) * np.exp(-t / .035) + filt(nz(len(t)), 'band', [1500, 5500]) * np.exp(-u / .004) * .35 * (t >= .06)
def boom(d=2.4): t = T(d); return np.sin(TAU * (41 * t + 38 * .06 * (1 - np.exp(-t / .06)))) * np.exp(-t / .6) * np.minimum(1, t / .004) + filt(nz(len(t)), 'low', 300) * np.exp(-t / .09) * .3
def whoosh(d=.6, lo=180, hi=1500): return sweep(d, lo, hi, .55)
def motor(d):
    t = T(d); s = np.minimum(1, t / .3) * np.clip((d - t) / .4, 0, 1); ph = TAU * np.cumsum(52 + 40 * s) / SR; return (np.sin(ph) * .6 + np.sin(2 * ph) * .35 + np.sin(5.02 * ph) * .10 + filt(nz(len(t)), 'band', [300, 1200]) * .18) * s
def crackle(d=1.1):                                                   # the glitter after a firework
    t = T(d); n = len(t); x = np.zeros(n); i = rng.integers(int(.12 * SR), n - 400, 90); x[i] = rng.uniform(.2, 1, 90); return filt(fftconvolve(x, filt(nz(400), 'band', [2500, 9000]) * np.exp(-np.arange(400) / 60))[:n], 'high', 2000) * np.exp(-t / .45)
def shot(): t = T(.9); return filt(nz(len(t)), 'low', 900) * np.exp(-t / .07) * .8 + np.sin(TAU * (48 * t + 50 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / .22)
def beep(f): t = T(.16); return np.sin(TAU * f * t) * np.minimum(1, t / .004) * np.clip((.16 - t) / .05, 0, 1) * np.exp(-t / .12)
for i, t in enumerate((.02, 1., 2.)): add(beep(740), t, .16, send=.3, to='fx'); add(click(90), t, .22, to='fx')
for i in range(5): add(shot(), 3 + 2 * i, .34 if i else .55, send=.35, to='fx'); add(crackle(), 3.1 + 2 * i, .16, pan=(-.3, .3, -.2, .2, 0)[i], send=.3, to='fx')
for i in range(4): add(whoosh(.5), 4.6 + 2 * i, .10, to='fx')
add(shot(), 13, .55, send=.5, to='fx'); add(crackle(1.6), 13.1, .2, send=.4, to='fx'); add(whoosh(1.5, 150, 2600), 13.45, .22, send=.3, to='fx')
add(click(80, .25), 15, .55, send=.6, to='fx'); add(boom(), 15, .60, send=.5, to='fx')
for t, x in ((15.13, .6), (16, 0), (16.5, -.6), (17.07, .5), (17.8, .3), (18.2, -.5), (18.8, .6)): add(shot(), t, .13, pan=x, send=.7, to='fx'); add(crackle(), t + .15, .10, pan=x, send=.5, to='fx')
# ---- room for the effects, then master
q = T(1.6); ir = np.stack([filt(nz(len(q)), 'band', [180, 4200]) * np.exp(-q / .34) for _ in (0, 1)], 1); ir *= np.minimum(1, q / .01)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(bus['verb'][:, c], ir[:, c])[:N] for c in (0, 1)], 1)
a, b = int(16.96 * SR), int(18.6 * SR); src = bus['mus'][a:b] * np.minimum(1, np.arange(b - a) / SR / .02)[:, None] * np.clip((b - a - np.arange(b - a)) / SR / .5, 0, 1)[:, None]   # the last hit rings on under the logo
q = T(4.5); hall = np.stack([filt(nz(len(q)), 'band', [110, 3800]) * np.exp(-q / .95) * np.minimum(1, q / .03) for _ in (0, 1)], 1); hall /= np.sqrt((hall ** 2).sum(0)); r = np.stack([fftconvolve(src[:, c], hall[:, c]) for c in (0, 1)], 1)[:N - a]; bus['mus'][a:a + len(r)] += r * .55
ride = np.interp(tt, [0, 2.9, 3, 12.9, 13.1, 20], [.95, .95, 1, 1, 1, 1]); mus = bus['mus'] * ride[:, None]; fx = bus['fx'] + wet * .5; fade = np.where(tt < 18.7, 1., np.cos(np.pi / 2 * np.clip((tt - 18.7) / 1.28, 0, 1)) ** 2)
def lufs(x):
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    p = np.array([(y[i:i + 19200] ** 2).mean(0).sum() for i in range(0, N - 19199, 4800)]); L = lambda v: -.691 + 10 * np.log10(v + 1e-15); p = p[L(p) > -70]; return L(p[L(p) > L(p.mean()) - 10].mean())
gain = 10 ** ((TARGET - lufs(mus)) / 20); mix = (mus * gain + fx) * fade[:, None]
def limit(x):
    c = 10 ** (PEAK / 20); pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); g = np.minimum(1, c / np.maximum(pk, 1e-9)); w = np.hanning(1923)[1:-1]; g = np.convolve(np.pad(minimum_filter1d(g, 1921), 960, mode='edge'), w / w.sum(), 'valid'); return x * g[:, None], g
k = 1.
for _ in range(4): out, gr = limit(mix * k); k *= 10 ** ((TARGET - lufs(out)) / 20)
out, gr = limit(mix * k); out[-1] = 0; assert out.shape == (N, 2) and np.isfinite(out).all() and np.abs(out).max() < .99
with wave.open('output/ny_music.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(out * 32767).astype('<i2').tobytes())
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); s = lambda x, a, b: db(x[int(a * SR):int(b * SR)])
print(f'LUFS {lufs(out):.2f}  limiter max {20 * np.log10(gr.min()):.1f} dB, over 3 dB {100 * (gr < .708).mean():.1f}%')
for a, b in ((0, 1), (1, 3), (3, 13), (13, 15), (15, 17), (17, 18), (18, 19), (19.9, 20)): print(f'{a:5.1f}-{b:4.1f} total {s(out, a, b):6.1f}  music {s(mus * gain * k, a, b):6.1f}  fx {s(fx * k, a, b):6.1f}')
# joins: beat phase either side and no clicks
from scipy.signal import find_peaks
lo = filt(mus.mean(1), 'low', 130, 4); e = np.sqrt(np.convolve(lo ** 2, np.ones(240) / 240, 'same')[::48]); fl = np.maximum(np.diff(np.log(e + 1e-3)), 0)
for a, b, o in ((0, 3, 0), (3, 13, 0), (13, 15, 0), (15, 17, 0)):
    g = fl[int((a + 0) * 1000):int(a * 1000) + int((b - a) * 2) * 500].reshape(-1, 500).mean(0); print('beat phase', a, int(np.convolve(np.r_[g[-5:], g, g[:5]], np.ones(5) / 5, 'same')[5:-5].argmax()), 'ms')
d = np.abs(np.diff(mus.mean(1))); print('join steps vs local p99.9', [round(float(d[int((t - .04) * SR):int((t + .02) * SR)].max() / np.percentile(d[int((t - 1) * SR):int((t + 1) * SR)], 99.9)), 2) for t in (3, 13, 15, 17)])
