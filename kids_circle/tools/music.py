"""Light, cheerful original background music, synthesised in numpy (no samples, no licensing).

C major, 112 bpm: marimba melody, glockenspiel sparkles, pizzicato-style bass, soft claps and
shaker. Ends on a ringing tonic chord with a gentle fade.
Usage: python3 tools/music.py out.wav duration_seconds
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
DUR = float(sys.argv[2])
N = int(SR * DUR)
BEAT = 60 / 112
rng = np.random.default_rng(11)
C4 = 261.63


def hz(semi): return C4 * 2 ** (semi / 12)


def add(buf, sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i]
    buf[0, i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan))
    buf[1, i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))


def marimba(f, dur=0.9):
    n = int(SR * dur); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / .32) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / .05)
    a = int(.002 * SR); s[:a] *= np.linspace(0, 1, a)
    return s


def glock(f, dur=1.4):
    n = int(SR * dur); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / tau) for r, a, tau in [(1, 1, .7), (2.76, .4, .25), (5.4, .2, .1)]) * .5


def bass(f, dur=.45):
    n = int(SR * dur); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t / .18)
    a = int(.004 * SR); s[:a] *= np.linspace(0, 1, a)
    return s


def clap():
    n = int(SR * .18); t = np.arange(n) / SR
    e = sum(np.exp(-np.maximum(t - d, 0) / .012) * (t >= d) for d in (0, .008, .016))
    return sosfilt(butter(2, [900, 5000], "band", fs=SR, output="sos"), rng.standard_normal(n) * e) * .6


def shaker():
    n = int(SR * .06); t = np.arange(n) / SR
    return sosfilt(butter(2, 6000, "high", fs=SR, output="sos"), rng.standard_normal(n) * np.sin(np.pi * t / .06) ** 2)


# 4-bar loop: C - G - Am - F  (bass roots, chord tones for the melody)
PROG = [(0, [0, 4, 7]), (7, [7, 11, 14]), (9, [9, 12, 16]), (5, [5, 9, 12])]
# melody pattern per bar, (beat offset, chord-tone index or scale step above), playful and bouncy
MEL = [[(0, 2), (.5, 1), (1, 0), (1.5, 1), (2, 2), (3, 3)],
       [(0, 1), (.75, 2), (1.5, 1), (2, 0), (3, 1)],
       [(0, 2), (.5, 2), (1, 1), (2, 0), (2.5, 1), (3, 2)],
       [(0, 0), (1, 1), (1.5, 2), (2, 3), (3, 2), (3.5, 1)]]


def main(out):
    mix = np.zeros((2, N))
    bar = 4 * BEAT
    nbars = int(np.ceil(DUR / bar))
    end_bar = int(DUR // bar) - 1                      # last full bar: final chord
    for b in range(nbars):
        t0 = b * bar
        if b >= end_bar:
            if b == end_bar:
                for semi in (0, 4, 7, 12):
                    add(mix, marimba(hz(semi + 12), 2.5), t0, pan=(semi - 6) / 30, gain=.35)
                add(mix, glock(hz(24)), t0, pan=.2, gain=.25)
                add(mix, bass(hz(-24), 1.5), t0, gain=.5)
            continue
        root, ch = PROG[b % 4]
        tones = ch + [c + 12 for c in ch]
        intro = b < 1
        for off, k in MEL[b % 4]:
            add(mix, marimba(hz(tones[k] + 12)), t0 + off * BEAT, pan=.15, gain=.32 if not intro else .24)
        if b % 2 == 1:
            add(mix, glock(hz(tones[2] + 24)), t0 + 3.5 * BEAT, pan=.3, gain=.12)
        if not intro:
            for k, off in enumerate((0, 1.5, 2, 3)):     # bouncy bass
                add(mix, bass(hz(root - 24 + (12 if k == 2 else 0))), t0 + off * BEAT, gain=.45)
            for off in (1, 3):
                add(mix, clap(), t0 + off * BEAT, pan=-.1, gain=.22)
            for e in range(8):
                add(mix, shaker(), t0 + e * BEAT / 2, pan=.35, gain=.05 if e % 2 else .08)
    t = np.arange(N) / SR
    ir_n = int(SR * .9); ti = np.arange(ir_n) / SR
    ir = np.stack([rng.standard_normal(ir_n) * np.exp(-ti / .22) for _ in range(2)]) * .04
    mix = mix + np.stack([fftconvolve(mix[c], ir[c])[:N] for c in range(2)]) * .6
    mix *= np.clip(t / .15, 0, 1) * np.clip((DUR - t) / 1.5, 0, 1) ** 1.5
    mix *= 0.6 / np.abs(mix).max()
    wavfile.write(out, SR, (mix.T * 32767).astype(np.int16))


if __name__ == "__main__":
    main(sys.argv[1])
