"""Light music bed + sound design + Ruhaan VO for Reel 10 (Dadaji vs me), animated.
usage: python3 mix.py  ->  reels10/audio/mix/dadaji_mix.wav (-14 LUFS, <= -1 dBTP)
Picture: the anidoodle film reel10 (1182 frames) + the shared finale (165 frames, film/src/scenes/S7Finale)."""
import json, os, sys
import numpy as np, soundfile as sf, pyloudnorm as pyln
HERE = os.path.dirname(os.path.abspath(__file__)); ROOTDIR = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOTDIR, 'audio', 'scripts'))
from synth import *  # noqa
from scipy.signal import resample_poly
SFX = os.path.join(ROOTDIR, 'audio', 'sfx'); FPS = 30; OFFSET = 0.3
FIN = 1182; DUR = (FIN + 165) / FPS; HIT = (FIN + 46) / FPS
BEAT = 60 / 92; BAR = 4 * BEAT
CH = {'G': ['G3', 'B3', 'D4', 'A4'], 'D': ['D4', 'F#4', 'A4', 'E5'], 'Em': ['E4', 'G4', 'B4', 'F#5'], 'C': ['C4', 'E4', 'G4', 'D5'],
      'Am': ['A3', 'C4', 'E4', 'B4'], 'Bm': ['B3', 'D4', 'F#4', 'C#5']}
ROOT = {'G': 'G2', 'D': 'D2', 'Em': 'E2', 'C': 'C2', 'Am': 'A1', 'Bm': 'B1'}
f2s = lambda fr: fr / FPS

def rec(name, gain=1.0, dur=None):
    x, sr = sf.read(os.path.join(SFX, name), always_2d=True); x = x.T
    if dur: x = x[:, :int(dur * sr)]
    f = min(int(0.05 * SR), x.shape[1] // 2); x[:, -f:] *= np.linspace(1, 0, f); x[:, :f] *= np.linspace(0, 1, f)
    return x * gain

music, sfx = Track(DUR), Track(DUR)
def bars(t0, t1, seq, pat='arp', gain=1.0, pad=0.10, bass=0.10, shaker=0.0, bells=0.0, bright=0.55):
    t, k = t0, 0
    while t < t1 - 0.05:
        c = seq[k % len(seq)]; dd = min(BAR, t1 - t); notes = [m(x) for x in CH[c]]
        music.add(t, supersaw(notes, dd + 0.4, a=0.5, r=0.9, detune=0.1, voices=5) * pad * gain)
        if bass: music.add(t, sub(m(ROOT[c]), min(dd, BEAT * 2) + 0.2, a=0.02, r=0.4) * bass * gain); music.add(t + 2 * BEAT, sub(m(ROOT[c]), BEAT * 1.6, a=0.02, r=0.4) * bass * 0.7 * gain) if dd > 2.2 * BEAT else None
        if pat == 'arp':
            order = [0, 2, 1, 3, 2, 1, 3, 2]
            for s_ in range(8):
                tn = t + s_ * BEAT / 2
                if tn < t1: music.add(tn, pan(pluck(notes[order[s_]] + (12 if s_ in (3, 6) else 0), 1.1, bright=bright, decay=4.5), -0.25 if s_ % 2 else 0.25) * 0.11 * gain)
        elif pat == 'sparse':
            for s_ in (0, 3, 6):
                tn = t + s_ * BEAT / 2
                if tn < t1: music.add(tn, pluck(notes[[0, 2, 1][s_ // 3]], 1.6, bright=0.3, decay=3.0) * 0.1 * gain)
        if shaker:
            for s_ in range(8):
                tn = t + s_ * BEAT / 2
                if tn < t1: music.add(tn, pan(hat() * (0.6 if s_ % 2 else 1.0), 0.3) * shaker * gain)
        if bells: music.add(t, bell(notes[3] + 12, 2.4) * bells * gain)
        t += BAR; k += 1

# sections land on the picture's cuts (frames of film reel10)
bars(0.0, f2s(221), ['G', 'D', 'Em', 'C'], 'arp', gain=0.9, bright=0.6)
bars(f2s(221), f2s(401), ['Em', 'C', 'Am', 'Bm'], 'sparse', gain=0.8, pad=0.12, bass=0.08)
bars(f2s(401), f2s(583), ['C', 'G', 'Am', 'D'], 'arp', gain=0.7, bright=0.45)
bars(f2s(583), f2s(767), ['G', 'D', 'Em', 'C'], 'arp', gain=1.0, shaker=0.05, bright=0.7)
bars(f2s(767), f2s(1011), ['C', 'G', 'Am', 'Em'], 'sparse', gain=0.75, pad=0.12, bells=0.12)
bars(f2s(1011), f2s(FIN), ['G', 'D', 'Em', 'C'], 'arp', gain=1.0, shaker=0.05, bells=0.10, bright=0.7)
# the finale: a held G chord and the brand chime on the logo
music.add(f2s(FIN), supersaw([m(x) for x in ['G3', 'D4', 'G4', 'B4', 'A4']], DUR - f2s(FIN), a=0.05, r=2.2, detune=0.12, voices=5) * 0.14)
music.add(f2s(FIN), sub(m('G1'), DUR - f2s(FIN), a=0.02, r=2.0) * 0.12)
music.add(HIT - 0.8, reverse_swell(0.8) * 0.25)
for dt, n_, g in [(0, 'G5', 0.4), (0.19, 'D6', 0.34), (0.42, 'G6', 0.3), (0.42, 'B5', 0.22)]: music.add(HIT + dt, bell(m(n_), 2.6) * g)

# sound design (soft, under the voice)
sfx.add(0, rec('amb_wind_meadow_light.wav', 0.35, 7.4))
sfx.add(f2s(158), rec('fire_fast_ignition.wav', 0.45))
sfx.add(f2s(166), rec('fire_big_burning.wav', 0.3, f2s(321) - f2s(166)))
sfx.add(f2s(221), rec('amb_wind_blowing.wav', 0.25, f2s(401) - f2s(221)))
for s in (352, 359, 366): sfx.add(f2s(s), rec('sparkle_touch.wav', 0.18))
sfx.add(f2s(401), rec('amb_breeze_trees.wav', 0.25, f2s(583) - f2s(401)))
sfx.add(f2s(519), rec('ui_notify_dry_popup.wav', 0.35))
sfx.add(f2s(583), rec('ind_tractors_field.wav', 0.3, f2s(667) - f2s(583)))
for s in (602, 620, 638, 656): sfx.add(f2s(s) + 0.3, rec('hit_soft_drum_subtle.wav', 0.25))
sfx.add(f2s(689), rec('ui_option_select.wav', 0.3))
sfx.add(f2s(717), rec('hit_drum_deep.wav', 0.45))
sfx.add(f2s(740), rec('ind_pour_gravel_avalanche.wav', 0.22, 1.0))
sfx.add(f2s(908) - 0.2, rec('paper_pages_moving.wav', 0.3, 0.8))
for i in range(12): sfx.add(f2s(910 + i * 3), tick(2600 + i * 40, 0.02) * 0.12)
for i in range(5): sfx.add(f2s(1024 + i * 7), rec('ui_click_hover.wav', 0.2))
sfx.add(f2s(1077), rec('sparkle_light_sweep.wav', 0.35))

# ---------------------------------------------------------------- mix (as in the approved reels)
N = int(DUR * SR)
vo, sr = sf.read(os.path.join(HERE, 'audio', 'vo', 'dadaji.wav')); assert sr == SR
voT = np.zeros(N); i0 = int(OFFSET * SR); voT[i0:i0 + len(vo)] = vo[: N - i0]
vo_p = fx(voT.astype(np.float32), Pedalboard([HighpassFilter(cutoff_frequency_hz=80), Compressor(threshold_db=-20, ratio=3, attack_ms=5, release_ms=80)]))
mus = fx(music.buf[:, :N].astype(np.float32), Pedalboard([HighpassFilter(cutoff_frequency_hz=30), Chorus(rate_hz=0.3, depth=0.15, mix=0.2), Reverb(room_size=0.75, wet_level=0.25, dry_level=0.9, width=1.0)]))
sx = fx(sfx.buf[:, :N].astype(np.float32), Pedalboard([Reverb(room_size=0.4, wet_level=0.12, dry_level=1.0)]))
env = np.convolve(np.abs(vo_p), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode='same')
gate = (env > 0.01).astype(float); duck = np.zeros_like(gate); g = 0.0
for i in range(0, len(gate), 32):
    tgt = gate[i]; c = np.exp(-32 / ((0.06 if tgt > g else 0.35) * SR)); g = tgt + (g - tgt) * c; duck[i:i + 32] = g
lo = lp(mus, 220); hi_ = mus - lo
mus_d = lo * (1 - 0.3 * duck) + hi_ * (1 - 0.55 * duck); sx_d = sx * (1 - 0.35 * duck)
meter = pyln.Meter(SR); LU = lambda x: meter.integrated_loudness(x.T if x.ndim == 2 else x)
v2 = np.stack([vo_p, vo_p]) * 0.7071; v2 *= 10 ** ((-15.5 - LU(v2)) / 20)
bed = mus_d + sx_d * 0.9; bed *= 10 ** ((-21.5 - LU(bed)) / 20)
full = v2 + bed
fade = int(1.0 * SR); full[:, -fade:] *= np.linspace(1, 0, fade) ** 1.5
full *= 10 ** ((-14 - LU(full)) / 20)
up = resample_poly(full, 4, 1, axis=1); up = fx(up.astype(np.float32), Pedalboard([Limiter(threshold_db=-1.6, release_ms=120)]))
full = resample_poly(up, 1, 4, axis=1); full *= 10 ** ((-14 - LU(full)) / 20)
tp = 20 * np.log10(np.abs(resample_poly(full, 4, 1, axis=1)).max())
if tp > -1.0: full *= 10 ** ((-1.0 - tp) / 20)
os.makedirs(os.path.join(HERE, 'audio', 'mix'), exist_ok=True)
sf.write(os.path.join(HERE, 'audio', 'mix', 'dadaji_mix.wav'), full.T, SR, subtype='PCM_24')
print(f'dadaji: {DUR:.2f}s  {LU(full):.2f} LUFS  TP {20 * np.log10(np.abs(resample_poly(full, 4, 1, axis=1)).max()):.2f} dBTP')
