"""Original 30 s corporate music bed, synthesised in numpy (no samples or third-party music).

D major, 100 bpm: soft piano chords (I-V-vi-IV), a muted pluck pulse, warm pad and a light
kick that enters after the intro; ends on a held tonic chord with a clean fade.
Usage: python3 tools/music.py out.wav [duration_seconds]
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
N = int(SR * DUR)
BEAT = 60 / 100
rng = np.random.default_rng(3)
D3 = 146.83


def hz(semi): return D3 * 2 ** (semi / 12)


def add(buf, sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[:N - i]
    buf[0, i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan))
    buf[1, i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))


def piano(f, dur=2.6, vel=1.0):
    n = int(SR * dur); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * k * (1 + 0.0003 * k * k) * t) * np.exp(-t / tau)
            for k, (a, tau) in enumerate([(1, 1.6), (.45, .9), (.22, .5), (.12, .3), (.06, .2)], 1))
    a = int(.004 * SR); s[:a] *= np.linspace(0, 1, a)
    rel = np.clip((dur - t) / .25, 0, 1)
    return s * rel * vel


def pluck(f, vel=1.0):
    n = int(SR * .35); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t / .07)
    return s * vel


def kick():
    n = int(SR * .35); t = np.arange(n) / SR
    f = 50 * (1 + 2.2 * np.exp(-t / .03))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12)


def hat():
    n = int(SR * .05); t = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-t / .012)
    return sosfilt(butter(2, 7000, "high", fs=SR, output="sos"), s)


def main(out):
    dry = np.zeros((2, N))
    # chords (semitones from D3): D, A/C#, Bm, G  — 2 bars each (4 beats per bar)
    prog = [[0, 7, 12, 16, 19], [-1, 7, 11, 16, 19], [-3, 9, 14, 17, 21], [-7, 7, 11, 14, 19]]
    bar = 4 * BEAT
    nbars = int(DUR / bar)
    for b in range(nbars):
        ch = prog[(b // 1) % 4] if b < nbars - 1 else [0, 7, 12, 16, 19, 24]
        last = b == nbars - 1
        for j, semi in enumerate(ch):
            add(dry, piano(hz(semi), 4.5 if last else 2.6, .5 if semi < 7 else .32), b * bar + j * 0.012, pan=(j - 2) * .12)
        if not last:
            # muted pulse in eighths on the chord tones (enters bar 1)
            if b >= 1:
                for e in range(8):
                    add(dry, pluck(hz(ch[1 + e % 3] + 12), .9 if e % 2 == 0 else .6), b * bar + e * BEAT / 2, pan=.3 if e % 2 else -.3, gain=.09)
            # light kick on 1 and 3 + soft hats from bar 2
            if b >= 2:
                for k in (0, 2): add(dry, kick(), b * bar + k * BEAT, gain=.32)
                for e in range(8):
                    if e % 2: add(dry, hat(), b * bar + e * BEAT / 2, pan=.4, gain=.05)
    # warm pad bed following the chords
    t = np.arange(N) / SR
    pad = np.zeros(N)
    for b in range(nbars):
        ch = prog[b % 4] if b < nbars - 1 else [0, 7, 12, 16]
        seg = (t >= b * bar) & (t < (b + 1) * bar + .3)
        for semi in ch[:4]:
            pad[seg] += np.sin(2 * np.pi * hz(semi) * t[seg]) * .12
    pad = sosfilt(butter(2, 1200, "low", fs=SR, output="sos"), pad) * np.interp(t, [0, 2, DUR - 3, DUR], [0, .8, .8, 0])
    dry += pad * .5
    # small room reverb
    ir_n = int(SR * 1.2); ti = np.arange(ir_n) / SR
    ir = np.stack([rng.standard_normal(ir_n) * np.exp(-ti / .35) for _ in range(2)]) * .05
    mix = dry + np.stack([fftconvolve(dry[c], ir[c])[:N] for c in range(2)]) * .5
    mix *= np.clip(t / .3, 0, 1) * np.clip((DUR - t) / 1.6, 0, 1) ** 1.5
    mix *= 0.6 / np.abs(mix).max()
    wavfile.write(out, SR, (mix.T * 32767).astype(np.int16))


if __name__ == "__main__":
    main(sys.argv[1])
