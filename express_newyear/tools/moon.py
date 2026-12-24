"""Redraws the moon's rim in a night frame as a clean circle (the renderer leaves it ragged). Only rim pixels that are a mix of moon and open sky are touched, so clouds, towers and the bird in front stay as they are."""
import cv2, numpy as np
def fit(m):
    c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not c: return None
    p = np.concatenate(c)[:, 0].astype(float); h, w = m.shape; p = p[(p[:, 0] > 2) & (p[:, 0] < w - 3) & (p[:, 1] > 2) & (p[:, 1] < h - 3)]
    if len(p) < 60: return None
    r = np.random.default_rng(1); best = (0, None)
    for _ in range(600):
        a, b, d = p[r.choice(len(p), 3, False)]; A = 2 * np.array([b - a, d - a]); y = np.array([b @ b - a @ a, d @ d - a @ a])
        if abs(np.linalg.det(A)) < 1e3: continue
        o = np.linalg.solve(A, y); R = np.linalg.norm(a - o); n = (np.abs(np.linalg.norm(p - o, axis=1) - R) < 1.2).sum()
        if 80 < R < 400 and n > best[0]: best = (n, (o, R))
    if best[0] < 60: return None
    o, R = best[1]
    N = lambda q: (np.asarray(q, float) - o) / R; D = lambda x, y: np.stack([x * x, x * y, y * y, x, y], -1); e = np.abs(np.linalg.norm(p - o, axis=1) - R); q = p[e < 7]
    for tol in (4, 2.5, 1.6, 1.4, 1.4):                  # perspective makes the disc slightly oval: refine as a general conic
        u = N(q); k = np.linalg.solve(D(*u.T).T @ D(*u.T) + 1e-4 * len(u) * np.diag([0, 0, 0, 0, 0]) + 1e-9 * np.eye(5), D(*u.T).T @ np.ones(len(u))); u = N(p); q = p[(np.abs(dist(k, *u.T)[0]) * R < tol) & (e < 9)]
        if len(q) < 60: return None
    return o, R, k
def dist(k, x, y):
    """signed distance to the conic (positive inside) and its outward normal"""
    F = k[0] * x * x + k[1] * x * y + k[2] * y * y + k[3] * x + k[4] * y - 1; gx, gy = 2 * k[0] * x + k[1] * y + k[3], k[1] * x + 2 * k[2] * y + k[4]; g = np.maximum(np.hypot(gx, gy), 1e-6); return -F / g, gx / g, gy / g
def clean(a):
    """a: BGR uint8 or float 0..255 at render size"""
    x = a[..., :3].astype(np.float32); moon = np.float32([206, 218, 222]); m = (np.abs(x - moon).max(2) < 26).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return a
    m = (l == 1 + st[1:, 4].argmax()).astype(np.uint8); c = fit(m)
    if c is None: return a
    o, R, c = c; Y, X = np.mgrid[:x.shape[0], :x.shape[1]].astype(np.float32); sd, nx, ny = dist(c, (X - o[0]) / R, (Y - o[1]) / R); sd = sd * R + .5; band = (np.abs(sd) < 4.5) & (np.abs(np.hypot(X - o[0], Y - o[1]) - R) < 12)
    at = lambda q: cv2.remap(x, (X + nx * (sd + q)).astype(np.float32), (Y + ny * (sd + q)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    out, inn = at(6.), at(-6.); sky = lambda s: (s[..., 0] > s[..., 2] * 2.2) & (s[..., 0] > 90) & (s[..., 2] < 60); good = band & sky(out) & (np.abs(inn - moon).max(2) < 26)
    v = inn - out; t = ((x - out) * v).sum(2) / np.maximum((v * v).sum(2), 1); good &= np.abs(x - out - v * np.clip(t, 0, 1)[..., None]).max(2) < 24
    k = np.clip(sd / 1.5 + .5, 0, 1)[..., None]; g = cv2.GaussianBlur(good.astype(np.float32), (0, 0), .6)[..., None] * good[..., None]; r = x * (1 - g) + (out * (1 - k) + inn * k) * g; b = a.copy(); b[..., :3] = r if a.dtype != np.uint8 else np.clip(r + .5, 0, 255); return b
