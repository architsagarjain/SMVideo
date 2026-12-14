"""Music + Anant VO mix for the Kundli reel. Music stays muffled (low-passed) through the hook, opens up while the phone
demo runs and hits full at the score reveal; it ducks under the voice. Usage: python3 make_audio.py MUSIC.mp3 VO.mp3 OUT.wav"""
import sys, subprocess, numpy as np
from scipy import signal
MUS, VO, OUT = sys.argv[1:4]; SR = 48000; TOTAL = 38.5; REVEAL = 18.6
def load(p):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    return a.reshape(-1, 2).copy()
m = load(MUS)[:int(TOTAL * SR)]; n = len(m); t = np.arange(n) / SR
lp = signal.sosfiltfilt(signal.butter(4, 650, "low", fs=SR, output="sos"), m, axis=0)
g = np.clip((t - 9.0) / (REVEAL - 9.0), 0, 1) ** 2.2; g[t >= REVEAL] = 1
mus = lp * (1 - g)[:, None] * 1.25 + m * g[:, None]
mus *= np.where(t < REVEAL, .55 + .25 * g, 1.0)[:, None]
mus *= np.clip((t - 0) / .8, 0, 1)[:, None] * np.clip((TOTAL - t) / 1.6, 0, 1)[:, None]
vo = load(VO)
# (take1 start, end) -> timeline start
SEG = [(0.00, 3.62, 0.30), (3.62, 4.62, 4.30), (4.78, 7.55, 5.70), (7.62, 10.20, 9.90), (10.22, 17.40, 12.50), (17.42, 19.80, 23.20), (19.85, 23.70, 30.80)]
v = np.zeros_like(mus)
for a, b, s in SEG:
    seg = vo[int(a * SR):int(b * SR)].copy(); k = int(.02 * SR); seg[:k] *= np.linspace(0, 1, k)[:, None]; seg[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(s * SR); v[i:i + len(seg)] += seg[:max(0, n - i)]
env = np.abs(v).max(1); env = signal.sosfiltfilt(signal.butter(2, 3, "low", fs=SR, output="sos"), (env > .01).astype(float))
duck = 1 - .55 * np.clip(env, 0, 1)
out = mus * duck[:, None] * .7 + v * 1.0
out /= max(1e-6, np.abs(out).max()) / .95
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", OUT], input=out.astype(np.float32).tobytes())
print("ok", n / SR)
