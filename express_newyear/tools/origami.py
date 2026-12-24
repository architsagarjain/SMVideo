"""The square page that becomes the paper crane.
State 0 is the flat calendar page; stage 1 is an exact rigid fold to the bird base (closed form, one degree of freedom);
stage 2 turns the two lower flaps up into neck and tail and opens the wings. Same mesh and UVs throughout, so the print folds with it."""
import numpy as np
from scipy.optimize import least_squares
S2 = 2 ** .5; A = S2 - 1
# flat primary points (corners on the axes, side 2): O centre, P petal points, C wing corners, D neck/tail corners
def flat():
    v = {'O': (0, 0, 0)}
    for sx in (1, -1):
        for sy in (1, -1): v[f'P{sx}{sy}'] = (sx * A, sy * A, 0)
        v[f'D{sx}'] = (sx * S2, 0, 0)
    for sy in (1, -1): v[f'C{sy}'] = (0, sy * S2, 0)
    return {k: np.array(p, float) for k, p in v.items()}
RHO, NK, HD, WG = .53, .30, .80, .52
def derive(v):
    """extra crease points as fixed fractions of the primary faces"""
    o = dict(v); L = lambda a, b, t: a + (b - a) * t
    for sx in (1, -1):
        D = v[f'D{sx}']; o[f'R{sx}'] = R = L(v['O'], D, RHO); o[f'NR{sx}'] = L(R, D, NK); o[f'HR{sx}'] = L(R, D, HD)
        for sy in (1, -1):
            P, C = v[f'P{sx}{sy}'], v[f'C{sy}']; q = f'{sx}{sy}'
            o['Q' + q] = Q = L(D, C, .5); o['NP' + q] = L(P, D, NK); o['HP' + q] = L(P, D, HD); o['NQ' + q] = L(Q, D, NK); o['HQ' + q] = L(Q, D, HD); o['W' + q] = L(P, C, WG); o['X' + q] = L(Q, C, WG)
    for sy in (1, -1): o[f'WM{sy}'] = L((v[f'P1{sy}'] + v[f'P-1{sy}']) / 2, v[f'C{sy}'], WG); o[f'PM{sy}'] = (v[f'P1{sy}'] + v[f'P-1{sy}']) / 2
    return o
FACES = []
for sy in (1, -1):
    FACES += [('O', f'P1{sy}', f'PM{sy}'), ('O', f'PM{sy}', f'P-1{sy}')]
    for sx in (1, -1):
        q = f'{sx}{sy}'; FACES += [('P' + q, 'W' + q, f'WM{sy}', f'PM{sy}'), ('W' + q, f'C{sy}', f'WM{sy}'), ('P' + q, 'Q' + q, 'X' + q, 'W' + q), ('W' + q, 'X' + q, f'C{sy}'),
            ('O', f'R{sx}', 'P' + q), ('P' + q, f'R{sx}', f'NR{sx}', 'NP' + q), ('NP' + q, f'NR{sx}', f'HR{sx}', 'HP' + q), ('HP' + q, f'HR{sx}', f'D{sx}'),
            ('P' + q, 'NP' + q, 'NQ' + q, 'Q' + q), ('NP' + q, 'HP' + q, 'HQ' + q, 'NQ' + q), ('HP' + q, f'D{sx}', 'HQ' + q)]
FLAT = derive(flat()); KEYS = list(FLAT)
def bird(t):
    """rigid stage, t 0 flat .. 1 bird base"""
    py = A * np.cos(t * np.pi / 2 * .985); pz = -np.sqrt(max(A * A - py * py, 0)); a = 2 * np.arctan2(pz, A); D = np.array([S2 * np.cos(a), 0, S2 * np.sin(a)]); P = np.array([A, py, pz])
    lp, ld = 1 + A * A, 4.0
    f = lambda c: [(c[0] - py) ** 2 + (c[1] - pz) ** 2 + A * A - lp, D[0] ** 2 + c[0] ** 2 + (c[1] - D[2]) ** 2 - ld]
    best = None
    for g in ((S2 * np.cos(t * 1.5), .6 * t), (S2 * (1 - t), .5858 * t), (.1, .5)):
        r = least_squares(f, g, xtol=1e-12, ftol=1e-12); z = r.cost + (0 if r.x[0] > -1e-3 and r.x[1] > -1e-3 else 1)
        if best is None or z < best[0] - 1e-9: best = (z, r.x)
    cy, cz = best[1]; v = {'O': np.zeros(3)}
    for sx in (1, -1):
        v[f'D{sx}'] = D * [sx, 1, 1]
        for sy in (1, -1): v[f'P{sx}{sy}'] = P * [sx, sy, 1]
    for sy in (1, -1): v[f'C{sy}'] = np.array([0, sy * cy, cz])
    return derive(v)
def crane(flap=.0):
    """the finished bird; flap raises (+) or lowers (-) the wings, radians"""
    v = {'O': np.array([0, 0, .03])}
    wa = .26 + flap; wb = wa * .55 - .06 + flap * .5
    for sy in (1, -1):
        v[f'PM{sy}'] = np.array([0, sy * .135, -.27]); r1, r2 = .60, .56
        w = v[f'PM{sy}'] + [0, sy * r1 * np.cos(wa), r1 * np.sin(wa)]; v[f'WM{sy}'] = w + [-.015, 0, .035]; v[f'C{sy}'] = w + [-.10, sy * r2 * np.cos(wb), r2 * np.sin(wb)]
        for sx in (1, -1):
            q = f'{sx}{sy}'; v['P' + q] = np.array([sx * .41, sy * .075, -.30]); v['W' + q] = w + [sx * .20 - .03, 0, 0]
            v['X' + q] = v['W' + q] * [.55, 1, 1] + [0, 0, -.022]; v['Q' + q] = np.array([sx * .16, sy * .05, -.60])
    for sx, tip, hd in ((1, (1.20, .70), None), (-1, (1.24, .74), None)):
        base = np.array([.30, -.42]); d = np.array(tip) - base; L = np.hypot(*d); u = d / L; n = np.array([u[1], -u[0]]); v[f'R{sx}'] = np.array([sx * .10, 0, -.68])
        for nm, t, w in (('N', .20, .085), ('H', .80, .040)):
            c = base + d * t
            v[f'{nm}R{sx}'] = np.array([sx * (c + n * w)[0], 0, (c + n * w)[1]])
            for sy in (1, -1): p = c - n * w; v[f'{nm}P{sx}{sy}'] = np.array([sx * p[0], sy * (.050 if nm == 'N' else .022), p[1]]); v[f'{nm}Q{sx}{sy}'] = np.array([sx * (c + n * w * .7)[0], sy * .008, (c + n * w * .7)[1]])
        e = base + d
        v[f'D{sx}'] = np.array([sx * e[0], 0, e[1]]) if sx < 0 else np.array([e[0] + .20, 0, e[1] - .30])
    return v
def _lens():
    E = set()
    for f in FACES:
        for i in range(len(f)):
            for j in range(i): E.add(tuple(sorted((f[i], f[j]))))
    return [(KEYS.index(a), KEYS.index(b), np.linalg.norm(FLAT[a] - FLAT[b])) for a, b in E]
def arr(v): return np.array([v[k] for k in KEYS])
def state(s, flap=0.):
    """s 0..1 flat to bird base, 1..2 bird base to crane"""
    if s <= 1: return arr(bird(max(s, 1e-4)))
    a, b = arr(bird(1)), arr(crane(flap)); t = s - 1; e = t * t * (3 - 2 * t); x = a + (b - a) * e
    k = np.sin(np.pi * t); q = np.array([(1 if 'D' in n else .55 if n[0] == 'H' else .2 if n[0] == 'N' else 0) for n in KEYS]); x[:, 0] += np.sign(a[:, 0] + b[:, 0]) * q * k * .55      # neck and tail swing out, not through
    E = _lens(); I = np.array([e[0] for e in E]); J = np.array([e[1] for e in E]); L0 = np.array([e[2] for e in E]); Lf = np.linalg.norm(b[I] - b[J], axis=1); L = L0 + (Lf - L0) * e
    for _ in range(60):
        d = x[J] - x[I]; l = np.linalg.norm(d, axis=1) + 1e-9; c = (d.T * ((l - L) / l * .5 * .35)).T; g = np.zeros_like(x); np.add.at(g, I, c); np.add.at(g, J, -c); x += g * k
    return x
UV = (arr(FLAT)[:, :2] @ np.array([[1, 1], [-1, 1]]) / S2 + 1) / 2      # page corners back to an upright square
