"""Original score, fully synthesised: low strings, plucked ostinato, big slow drums, and sounds on picture. python3 tools/music.py out.wav [score|fx]"""
import json, os, sys, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
J = json.load(open(os.path.join(os.path.dirname(__file__), '../video/src/timing.json'))); ST, a = {}, 0
for s in J['scenes']: ST[s['name']] = a / 30; a += s['dur']
CUT = os.environ.get('CUT'); B = 0.6; PIC = dict(ST)
if CUT:
    B = 1247 / 69 / 30; J['scenes'] = [s for s in J['scenes'] if s['name'] in ('Open', 'History', 'India', 'Sites', 'Lift', 'Work', 'Name')]; ST = dict(zip([s['name'] for s in J['scenes']], [k * B for k in (0, 10, 20, 27, 36, 51, 58)])); PIC = {n: f / 30 for n, f in dict(Open=0, History=180, India=356, Sites=492, Lift=654, Work=922, Name=1049).items()}; a = 1247
TAIL = CUT == '2'                                           # the closing section re-timed: every cut on a beat, frames as in video/src/Tail.tsx
if TAIL:
    J['scenes'] = [dict(name=n) for n in ('Open', 'History', 'India', 'Sites', 'Lift', 'Win', 'Work', 'Name')]; ST = dict(zip([s['name'] for s in J['scenes']], [k * B for k in (0, 10, 20, 27, 36, 43, 55, 63)])); PIC.update(Win=43 * B, Work=55 * B, Name=63 * B); a = 1404
SR = 48000; DUR = a / 30; N = round(SR * DUR); rng = np.random.default_rng(5); names = [s['name'] for s in J['scenes']]
S = lambda n, f: PIC.get(n, -99) + f / 30; T = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, k, fc, o=2: sosfilt(butter(o, np.array(fc) / (SR / 2), k, output='sos'), x)
bus = {k: np.zeros((N, 2)) for k in ('dry', 'duck', 'verb')}
def add(x, t, g=1., pan=0., send=0., to='dry'):
    i = int(t * SR); 
    if t < -20: return
    if i < 0: x, i = x[-i:], 0
    j = min(N, i + len(x))
    if j <= i: return
    st = np.outer(x[:j - i] * g, [np.sqrt(.5 * (1 - pan)), np.sqrt(.5 * (1 + pan))]); bus[to][i:j] += st
    if send: bus['verb'][i:j] += st * send
nz = lambda n: rng.standard_normal(n)
def strings(m, d, bright=1400, att=.25):
    t = T(d + .7); f = hz(m); v = 1 + .0025 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6) * np.minimum(1, t / .8); x = np.zeros(len(t)); ph = np.cumsum(v) / SR
    for det in (-.007, -.003, .002, .006): x += 2 * ((ph * f * (1 + det) + rng.random()) % 1) - 1
    return filt(x / 4, 'low', bright) * np.minimum(1, t / att) * np.clip((d + .7 - t) / .7, 0, 1)
def pluck(m, d=.7, v=1.):
    t = T(d); f = hz(m); x = sum((.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * t * (1 + .0003 * k * k)) * np.exp(-t * (5 + 2.6 * k)) for k in range(8)); return (x + filt(nz(len(t)), 'band', [900, 4000]) * np.exp(-t / .006) * .25) * np.minimum(1, t / .002) * v
def drum(f0=52, d=1.1):
    t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 + 70 * np.exp(-t / .03)) / SR) * np.exp(-t / .26) + filt(nz(len(t)), 'low', 700) * np.exp(-t / .05) * .55 + filt(nz(len(t)), 'band', [1500, 5000]) * np.exp(-t / .008) * .16
def frame(d=.3): t = T(d); return np.sin(2 * np.pi * np.cumsum(120 + 80 * np.exp(-t / .015)) / SR) * np.exp(-t / .07) + filt(nz(len(t)), 'band', [500, 3000]) * np.exp(-t / .02) * .4
def hat(v=1): t = T(.08); return filt(nz(len(t)), 'high', 7000) * np.exp(-t / .02) * v
def clap(): t = T(.4); return filt(nz(len(t)), 'band', [900, 5000]) * (sum((t >= o) * np.exp(-np.maximum(0, t - o) / .008) for o in (0, .012, .024)) * .5 + np.exp(-t / .09) * .5)
def sub(m, d): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / .008) * np.clip((d - t) / .08, 0, 1)
def bell(m, d=3): t = T(d); f = hz(m); return sum(q * np.sin(2 * np.pi * f * r * t) * np.exp(-t * e) for q, r, e in ((1, 1, 1.5), (.35, 2.01, 2.6), (.16, 3.9, 5))) * np.minimum(1, t / .002)
def steel(d=3): t = T(d); return sum(q * np.sin(2 * np.pi * f * t + f) * np.exp(-t * e) for q, f, e in ((1, 146.8, 2.2), (.7, 220.5, 2.8), (.5, 371, 4), (.35, 588, 5), (.25, 913, 7), (.15, 1480, 10))) * np.minimum(1, t / .001)
def sweep(d, f0, f1, pk=.6):
    x = nz(int(d * SR)); o = np.zeros(len(x)); H = 1024; w = np.hanning(2 * H)
    for i in range(0, len(x) - 2 * H, H): c = f0 * (f1 / f0) ** (i / len(x)); o[i:i + 2 * H] += filt(x[i:i + 2 * H], 'band', [c * .7, min(c * 1.5, 20000)], 1) * w
    q = np.arange(len(x)) / len(x); return o * np.where(q < pk, (q / pk) ** 2, ((1 - q) / max(1 - pk, 1e-3)) ** 1.5)
def creak(d, f0=95, rate=16):                             # rope taking load
    t = T(d); r = rate * (1 + .5 * np.sin(2 * np.pi * .7 * t)); p = np.cumsum(r) / SR % 1; x = nz(len(t)) * np.exp(-p * 9); return (filt(x, 'band', [f0 * 3, f0 * 9]) + .6 * filt(x, 'band', [f0, f0 * 2])) * np.sin(np.pi * np.clip(t / d, 0, 1))
def winch(d, f0=70, f1=110): t = T(d); f = np.linspace(f0, f1, len(t)); p = np.cumsum(f) / SR; x = 2 * (p % 1) - 1 + .5 * np.sin(2 * np.pi * 5 * p); return filt(x, 'band', [120, 900]) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5
def rumble(d): t = T(d); return filt(nz(len(t)), 'band', [35, 220]) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8
def crumble(d, n):
    x = np.zeros(int(d * SR))
    for k in rng.integers(0, len(x) - 3000, n): m = rng.integers(300, 2600); x[k:k + m] += filt(nz(m), 'low', rng.uniform(700, 2600)) * np.exp(-np.arange(m) / (m / 5)) * rng.random() ** 2
    return x
def engine(d): t = T(d); f = 42 + 8 * np.sin(np.pi * t / d); p = np.cumsum(f) / SR; return filt(sum(np.sin(2 * np.pi * p * k + k) / k ** .7 for k in range(1, 14)) + nz(len(t)) * .5, 'low', 420) * np.sin(np.pi * np.clip(t / d, 0, 1))
def tick(): t = T(.05); return filt(nz(len(t)), 'band', [2200, 5200]) * np.exp(-t / .005) + np.sin(2 * np.pi * 1700 * t) * np.exp(-t / .009) * .4
def thud(): t = T(.35); return np.sin(2 * np.pi * np.cumsum(64 + 60 * np.exp(-t / .02)) / SR) * np.exp(-t / .08) + filt(nz(len(t)), 'low', 900) * np.exp(-t / .02) * .4

# ---- harmony, laid out scene by scene so that every cut lands on a chord
Bm, G, D, A, Em, Fs = (35, (62, 66, 71, 74)), (31, (62, 67, 71, 74)), (38, (62, 66, 69, 74)), (33, (61, 64, 69, 73)), (40, (64, 67, 71, 76)), (30, (61, 66, 70, 73))
PLAN = {'Open': [(6, Bm), (4, G)], 'History': [(4, Bm), (6, G)], 'Fleet': [(4, D), (5, A)], 'India': [(4, Bm), (4, G)], 'Sites': [(4, D), (5, A)], 'Lift': [(4, Bm), (3, G), (4, D), (5, A)], 'Tank': [(4, Em), (4, A)], 'Egg': [(4, G), (5, A)], 'Wind': [(4, D), (5, G)], 'Work': [(4, Bm), (3, A)], 'Name': [(2, G), (2.3333, A), (6.6667, D)]}
if CUT: PLAN.update(India=[(4, Bm), (3, G)], Lift=[(4, Bm), (3, G), (4, D), (4, A)])
if TAIL: PLAN.update(Lift=[(4, Bm), (3, G)], Win=[(4, D), (4, A), (4, Bm)], Work=[(4, G), (4, A)], Name=[(2, G), (2, A), (4, D), (2, G), (5.5, D)])
SEQ = []
for n in names:
    t = ST[n]
    for b, c in PLAN[n]: SEQ.append((t, b * B, c, n)); t += b * B
LEVEL = {'Open': .5, 'History': .75, 'Fleet': 1, 'India': 1, 'Sites': 1, 'Lift': 1.15, 'Tank': .8, 'Egg': .32, 'Wind': 1.05, 'Work': 1.2, 'Name': 1.1, 'Win': 1.05}
NEW = ('Win', 'Work', 'Name') if TAIL else ()
for t0, d, (b, ch), n in SEQ:
    L = LEVEL[n]
    for i, m in enumerate(ch): add(strings(m - 12 if i < 2 else m, d, 700 + 1100 * L), t0, .062 * L + .012, (-.6, .5, -.25, .6)[i], .5, 'duck')
    add(strings(b + 12, d, 420), t0, .12 * L + .02, 0, .2, 'duck')
    if n in ('Work', 'Name', 'Wind', 'Lift') and n not in NEW: add(strings(ch[3] + 12, d, 3000, .5), t0, .026 * L, .2, .8)
MEL = {'Fleet': [(0, 78), (2, 76), (3, 74), (4, 73), (6, 76), (8, 69)], 'India': [(0, 74), (2, 78), (3, 81), (4, 83), (6, 81)], 'Sites': [(0, 78), (2, 76), (3, 74), (4, 73), (6, 76), (8, 81)], 'Wind': [(0, 78), (2, 81), (3, 83), (4, 86), (6, 83), (8, 81)], 'Work': [(0, 83), (2, 81), (3, 78), (4, 76), (5, 81), (6, 85)], 'Name': [(0, 83), (2, 85), (4.3333, 86)]}
if TAIL: MEL.update(Win=[(0, 78), (2, 81), (4, 76), (6, 81), (8, 78), (10, 74)], Work=[(0, 79), (2, 83), (4, 81), (6, 85)], Name=[(0, 83), (2, 81), (4, 78), (8, 79), (10, 78)])
for n, l in MEL.items():
    if n not in ST: continue
    for i, (b, m) in enumerate(l): nx = l[i + 1][0] if i + 1 < len(l) else {'Name': 15.5 if TAIL else 11, 'Win': 12, 'Work': 8 if TAIL else 7, 'India': 7 if CUT else 8}.get(n, 9); add(strings(m, (nx - b) * B - .1, 1900 if n in NEW else 2600, .12), ST[n] + b * B, (.034 if n in NEW else .05) * LEVEL[n], .1, .9); add(strings(m - 12, (nx - b) * B - .1, 1500, .12), ST[n] + b * B, .05 * LEVEL[n], -.2, .6)
pat = [0, 2, 1, 3, 2, 3, 1, 2]; k = 0; t = 0.
while t < (ST['Name'] + 8 * B if TAIL else S('Name', 150)):
    c = [s for s in SEQ if s[0] <= t + 1e-6][-1]; n = c[3]; soft = n in ('Open', 'Egg') or (TAIL and t > ST['Name'] + 4 * B - 1e-6); m = c[2][1][pat[k % 8]] + (12 if k % 8 in (3, 5) or n == 'Egg' else 0)
    if not (n == 'Open' and t < 2.4): add(pluck(m, 1.1 if soft else .6, (.55 + .4 * (k % 4 == 0)) * (.75 if soft else 1)), t, .14, .4 if k % 2 else -.4, .45, 'dry' if soft else 'duck')
    t += B / 2 if soft else B / 4; k += 1
kicks = []; end = {n: (ST[names[i + 1]] if i + 1 < len(names) else DUR) for i, n in enumerate(names)}
for n in ('History', 'Fleet', 'India', 'Sites', 'Lift', 'Tank', 'Wind', 'Win', 'Work', 'Name'):
    if n not in ST: continue
    bars = round((end[n] - ST[n]) / B); q = LEVEL[n]
    for b in range(bars):
        t = ST[n] + b * B
        if n == 'Name' and b >= 4: break                                                             # everything stops for the landing
        if n == 'History' and 5.5 <= b * 1.0 < 8: continue                                       # the air goes out above the clouds
        if b % 4 in (0, 2) or (n in ('Lift', 'Work', 'Fleet', 'Win') and b % 4 == 3): add(drum(52 if b % 4 != 3 else 60), t, .42 * q, 0, .25); kicks.append(t)
        if b % 4 == 1: add(drum(66, .7), t + B / 2, .2 * q, -.3, .3)
        if n != 'Tank':
            if b % 2: add(clap(), t, .13 * q, .08, .6)
            for j in range(4): add(frame(), t + j * B / 4, (.0, .05, .09, .05)[j] * q, (-.5, .5, .3, -.3)[j], .3); add(hat((.5, .7, 1, .6)[j]), t + j * B / 4, .06 * q, .35)
        c = [s for s in SEQ if s[0] <= t + 1e-6][-1][2][0]
        for o, g in ((0, .2), (B * .5, .13), (B * .75, .11)): add(sub(c, .26), t + o, g * q, 0, 0, 'duck')
for n in [q for q in ('Fleet', 'Lift', 'Wind', 'Work', *(('Name',) if TAIL else ())) if q in ST]:                                                         # fills into the big scenes
    for i in range(8): add(frame(.35), ST[n] - B * 2 + i * B / 4, .05 + .025 * i, -.5 + i / 8, .4)

# ---- sounds on picture
for i, n in enumerate(names[1:]): add(sweep(.95, 260, 3600, .55), PIC[n] - .5, .2, (-.3, .3)[i % 2], .35)
def drop(t, n, g=.3): [add(tick(), t + i * .055, .06, -.5 + i / max(1, n), .3) for i in range(n)]; add(thud(), t + .5, g, 0, .4)
add(creak(2.6), .1, .55, -.2, .5); add(winch(3.6), S('Open', 44), .06, .2, .3); add(rumble(3.4), S('Open', 50), .5, 0, .3); add(sweep(1.9, 200, 5200, .97), S('Open', 84) - 1.9 + .3, .16, 0, .4)
for i in range(4): add(drum(46 + 4 * i), S('Open', 84 + 5 * i + 20), .36, -.45 + .3 * i, .5)
add(steel(), S('Open', 118), .09, .2, .9)
for i in range(30): add(tick(), S('History', 14 + i * 74 / 30), .05 + .001 * i, .5 if i % 2 else -.5, .3)
add(sweep(1.6, 400, 9000, .92), S('History', 60), .22, 0, .5); add(bell(78, 4), S('History', 104), .07, -.2, 1); add(bell(83, 4), S('History', 110), .05, .3, 1); drop(S('History', 112), 2, .4)
for i, f in enumerate((4, 22, 42, 62, 80)): add(engine(1.3), S('Fleet', f) - .2, .13, (-.6, .6)[i % 2], .15)
add(engine(2.2), S('Fleet', 46), .24, .4, .2); add(thud(), S('Fleet', 92), .6, 0, .4); add(steel(2), S('Fleet', 94), .07, .3, .8); drop(S('Fleet', 84), 2, .3)
add(rumble(3), S('India', -10), .5, 0, .3); add(sweep(3.4, 240, 2600, .7), S('India', -8), .10, 0, .5); drop(S('India', 40), 2, .45)
for i, f in enumerate(() if CUT else (10, 18, 24, 30, 36, 41, 46, 52, 57, 61, 65, 69, 74, 79, 85)): add(steel(1.1), S('India', f + 6), .028, (-.6, .6, -.2, .3)[i % 4], .5); add(frame(.4), S('India', f + 10), .10, (-.6, .6, -.2, .3)[i % 4], .4)
for i in range(24): add(tick(), S('Sites', 20 + 70 * (i / 24) ** .8), .07, rng.uniform(-.7, .7), .4); 
drop(S('Sites', 74), 2, .4); add(sweep(1.6, 2400, 300, .3), S('Sites', 16), .14, 0, .4)
add(creak(3.4, 70, 11), S('Lift', -2), .8, .2, .5); add(rumble(4), S('Lift', 0), .8, 0, .3); add(crumble(3.8, 170), S('Lift', 8), .45, 0, .4); drop(S('Lift', 26), 3, .5)
drop(S('Lift', 148), 3, .4)
for f in () if TAIL else (126, 180, 225): add(drum(48), S('Lift', f), .4, 0, .4); add(sweep(.35, 5000, 700, .1), S('Lift', f), .2, 0, .3)
t = T(3.1); w = filt(nz(len(t)), 'band', [250, 2400]); f = np.interp(t, [0, 3.1], [180, 620]); g = np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 7 * t))) / SR); add((w * .5 + g * .22 * (1 + .5 * np.sin(2 * np.pi * 9 * t))) * np.sin(np.pi * np.clip(t / 3.1, 0, 1)) ** .6, S('Tank', 2), .22, -.3, .4); add(bell(81), S('Tank', 90), .08, -.2, .9)
add(creak(1.9, 110, 13), S('Egg', 4), .3, 0, .5); add(bell(98, 1.6), S('Egg', 60), .10, 0, .9); add(tick(), S('Egg', 60), .22, 0, .6); add(sweep(1.3, 500, 2600, .7), S('Egg', 70), .08, 0, .4); drop(S('Egg', 84), 2, .4); drop(S('Egg', 96), 2, .45)
add(winch(2.9, 80, 120), S('Wind', -6), .05, .2, .3); add(steel(2.2), S('Wind', 82), .11, -.2, .9); add(thud(), S('Wind', 82), .45, -.2, .4)
for i in range(6): add(sweep(.8, 260, 800, .5), S('Wind', 104 + i * 9), .10 + .01 * i, -.4 + .1 * i, .3)
drop(S('Wind', 40), 2, .4); 
for i in range(0 if TAIL else 7): add(drum(44 if i % 2 == 0 else 54), S('Work', 18 * i), .34, 0, .4); add(sweep(.32, 6000, 800, .12), S('Work', 18 * i), .17, (-.4, .4)[i % 2], .3)
if TAIL:                                                                                       # one breath of air through each move, one low hit under each section, bells on the name
    for q in (47, 51, 57, 59, 61): add(sweep(.7, 300, 3000, .6), q * B - .42, .085, (-.3, .3)[q // 2 % 2], .35)
    for q in (43, 55): add(drum(42, 1.6), q * B, .4, 0, .5)
    add(sweep(1.7, 300, 8000, .97), 63 * B - 1.65, .2, 0, .5); add(drum(42, 1.8), 63 * B, .45, 0, .6)
    add(drum(38, 2.2), 67 * B, .95, 0, .7); add(drum(58, 1.2), 67 * B, .35, 0, .5); add(steel(4), 67 * B, .10, .1, 1); add(sweep(1.8, 900, 6000, .5), 67 * B + .2, .06, 0, .6)
    for q, m in ((67, 74), (67.5, 78), (68, 81), (69, 86), (71, 79), (71.5, 83), (73, 74), (73, 81), (73.5, 86), (74, 90)): add(bell(m, 3.6), q * B, .055 if q < 70 else .045, -.4 + (q - 67) / 9, 1)
    add(sweep(1.2, 300, 5200, .9), 73 * B - 1.08, .10, 0, .5); add(drum(40, 2.2), 73 * B, .75, 0, .7)
else:
    add(sweep(1.7, 300, 9000, .97), S('Name', 0) - 1.65, .24, 0, .5); add(drum(42, 1.8), S('Name', 0), .5, 0, .6); add(winch(2.7, 95, 70), S('Name', -4), .07, .2, .3); add(creak(2.6, 80, 12), S('Name', 0), .55, .1, .5)
    add(drum(38, 2.2), S('Name', 78), .95, 0, .7); add(drum(58, 1.2), S('Name', 78), .4, 0, .5); add(steel(4), S('Name', 78), .15, .1, 1); add(rumble(1.6), S('Name', 76), .5, 0, .4); add(sweep(1.8, 900, 7000, .5), S('Name', 86), .09, 0, .6); drop(S('Name', 100), 2, .25); add(bell(93, 1.8), S('Name', 88), .07, 0, .9)
    for f, m in ((80, 74), (89, 78), (98, 81), (107, 86), (134, 81), (143, 86), (152, 90)): add(bell(m, 3.6), S('Name', f), .06 if f < 120 else .035, -.4 + (f - 80) / 90, 1)
    if CUT: add(sweep(1.1, 300, 5200, .8), S('Name', 86) - .3, .10, 0, .5); add(drum(44, 1.6), S('Name', 112), .5, 0, .6)              # their own 2027 card
duck = np.ones(N)
for t in kicks: i = int(t * SR); e = 1 - .4 * np.exp(-np.arange(int(.45 * SR)) / SR / .13); duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e[:N - i])
q = T(2.8); wet = np.stack([fftconvolve(bus['verb'][:, c], filt(nz(len(q)), 'band', [200, 6000], 1) * np.exp(-q / .62) * np.minimum(1, q / .01))[:N] for c in (0, 1)], 1)
mix = bus['duck'] * duck[:, None] + bus['dry'] + wet * .036; mix = np.stack([filt(mix[:, c], 'high', 28) for c in (0, 1)], 1); mix /= np.percentile(np.abs(mix), 99.95); mix = np.tanh(mix * 1.25) / np.tanh(1.25) * .9
n = int(1.5 * SR); fd = np.ones(N); fd[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 1.3; mix = np.clip(mix * fd[:, None], -.98, .98)
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
r = lambda a, b: 20 * np.log10(np.sqrt((mix[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
print('len', N / SR, {n: round(r(ST[n], end[n]), 1) for n in names})
