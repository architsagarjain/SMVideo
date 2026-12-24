"""Everything the two 3D scenes need: terrain grid + baked sunlight, crane billboards, logo outlines. Writes video/public/g3/."""
import cv2, json, os, numpy as np
from scipy import ndimage as ni
O = 'video/public/g3/'; os.makedirs(O, exist_ok=True); G = 'video/public/geo/'
v = cv2.imread(G + 'h.png').astype(np.float32); el = (v[..., 2] * 256 + v[..., 1]) / 65535 * 8900; col = cv2.imread(G + 'col.jpg').astype(np.float32); mk = cv2.imread(G + 'mask.png', 0).astype(np.float32) / 255
H, W = mk.shape; UN = 10. / H; _e = cv2.GaussianBlur(el, (0, 0), 1.6); _b = cv2.GaussianBlur(el * mk, (0, 0), 45) / np.maximum(cv2.GaussianBlur(mk, (0, 0), 45), 1e-3); hh = .50 * (np.clip(_e - .62 * _b * np.clip((_b - 700) / 1500, 0, 1), 0, None) / 8900) ** .84; _d = ni.distance_transform_edt(mk > .5); hh *= np.clip(1 - (1 - np.clip(_d / 70, 0, 1)) ** 1.6 * .8 * np.clip(el / 1800, 0, 1), 0, 1)                                                    # world units, relief exaggerated
el_s = cv2.GaussianBlur(hh, (0, 0), 1.2); sd = ni.distance_transform_edt(mk > .5) - ni.distance_transform_edt(mk <= .5); sd = cv2.GaussianBlur(sd.astype(np.float32), (0, 0), 3.2); land = np.clip((sd + 7) / 13, 0, 1); land = land * land * (3 - 2 * land)
surf = -.10 + land * (.10 + .055 + el_s); NX = 1000; NY = round(NX * H / W); g = cv2.resize(cv2.GaussianBlur(surf, (0, 0), 1.7), (NX, NY), interpolation=cv2.INTER_AREA).astype(np.float32); g.tofile(O + 'terrain.f32')
# sun low in the west: slopes, long cast shadows, soft light in the valleys
gy, gx = np.gradient(cv2.GaussianBlur(hh, (0, 0), .8) / UN); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); az, al = np.radians(208), np.radians(31); s = np.array([np.cos(az) * np.cos(al), -np.sin(az) * np.cos(al) * -1 * -1, np.sin(al)]); s[1] = .34; s /= np.linalg.norm(s); lam = np.clip((n * s).sum(-1), 0, 1) / s[2]
sh = np.zeros((H // 2, W // 2), np.float32); hs = cv2.resize(hh, (W // 2, H // 2), interpolation=cv2.INTER_AREA); st = s[:2] / np.hypot(*s[:2]); tan = s[2] / np.hypot(*s[:2])
for d in range(2, 90, 2): M = np.float32([[1, 0, -st[0] * d], [0, 1, -st[1] * d]]); q = cv2.warpAffine(hs, M, (W // 2, H // 2), flags=1); sh = np.maximum(sh, np.clip((q - d * 2 * UN * tan - hs) / .008, 0, 1))
sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 1.2), (W, H)); ao = np.clip(1 + (cv2.GaussianBlur(hh, (0, 0), 1) - cv2.GaussianBlur(hh, (0, 0), 16)) * 7, .55, 1.25)
idx = ni.distance_transform_edt(mk < .9, return_distances=False, return_indices=True); c = col[idx[0], idx[1]]; m = c.mean(2, keepdims=True); c = m + (c - m) * 1.28; c = 255 * np.clip(c / 255, 0, 1) ** .72; c = c * np.float32([.92, 1.02, 1.05]); sun = np.float32([.86, .98, 1.08]); amb = np.float32([1.0, .82, .72])
lit = c * (sun * (lam * (1 - .82 * sh))[..., None] * .92 + amb * .42) * ao[..., None]; rim = np.clip(1 - sd / 11, 0, 1)[..., None] * (sd > -30)[..., None] * (el < 1500)[..., None]; lit = lit * (1 - rim * .55) + np.float32([176, 214, 232]) * rim * .55; cv2.imwrite(O + 'terrain.jpg', np.clip(lit, 0, 255), [1, 94])
PAD = 700; sd2 = -ni.distance_transform_edt(np.pad(mk, PAD) < .5); d = cv2.resize(np.float32(-sd2), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); a = np.exp(-d / 42) * .6 + np.exp(-d / 220) * .24; t = np.exp(-d / 75)[..., None]; w = np.float32([232, 226, 150]) * t + np.float32([214, 160, 70]) * (1 - t); wv = .5 + .5 * np.sin(d / 9 + cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, d.shape).astype(np.float32), (0, 0), 14) * 60); ring = np.exp(-((d - 5) / 1.6) ** 2) * .55; a = np.clip(a + ring, 0, .95); cv2.imwrite(O + 'shallow.png', np.dstack([w * (1 - ring[..., None]) + 250 * ring[..., None], a * 255]).clip(0, 255).astype(np.uint8))
meta = json.load(open(G + 'meta.json')); meta.update(nx=NX, ny=NY, pad=PAD / H * 10, ww=W / H * 10, wh=10)
# billboards, trimmed; [w, h, wheel line]
B = {}
def bill(n, im, a, g=None, mul=(1, 1, 1)):
    ys, xs = np.where(a > .4); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; g = (g if g is not None else y1) - y0; e = a[..., None]
    ii = ni.distance_transform_edt(a < .93, return_distances=False, return_indices=True); near = cv2.GaussianBlur(im[ii[0], ii[1]], (0, 0), 1.0); im = np.where(e < .93, near, im); cv2.imwrite(O + n + '.png', np.dstack([np.clip(im * np.float32(mul), 0, 255), a * 255])[y0:y1, x0:x1].astype(np.uint8)); B[n] = [int(x1 - x0), int(y1 - y0), int(g)]
f = cv2.imread('assets/cranes/900t_side.jpg').astype(np.float32); m = cv2.imread('assets/masks/900t_side.png', 0).astype(np.float32) / 255; m[1240:, 910:] = 0; m[:330, 838:] = 0; m[1200:1332, 832:] = 0
op = ni.binary_opening(m > .5, iterations=3); m *= cv2.dilate(op.astype(np.uint8), np.ones((5, 5))); m = np.clip((m - .35) / .6, 0, 1); K = 1.8; bill('c900', np.clip((cv2.resize(f, None, fx=K, fy=K, interpolation=2) - 128) * 1.1 + 142, 0, 255), np.clip(cv2.resize(m, None, fx=K, fy=K, interpolation=2), 0, 1), int(1424 * K))
z = np.load('.work/red2_rgba.npz'); bill('cred', z['img'].astype(np.float32), np.clip((z['a'].astype(np.float32) / 255), 0, 1), 1184)
for p in ('xcmg-xca900l8-1', 'terex-ac-160-2', 'tadano-atf-220g-5', 'sac-1600s-c7', 'demag-ac-400', 'demag-ac-435'):
    i = cv2.imread(f'video/public/x/f_{p}.png', -1).astype(np.float32); bill('t_' + p, i[..., :3], np.clip((i[..., 3] / 255 - .25) / .7, 0, 1), int(i.shape[0] * (.815 if p.startswith('xcmg') else 1 if '435' not in p else .97)))
meta['bill'] = B
# logo outlines, traced at 1/16 px
l = cv2.imread('assets/logo/express-cranes-logo.png', -1).astype(np.float32); a = l[..., 3] / 255; rgb = l[..., :3]; org = (rgb[..., 2] > rgb[..., 0] + 30); K = 2; out = []
for k, q in (('blue', a * ~org), ('orange', a * org)):
    b = cv2.GaussianBlur(cv2.resize(q.astype(np.float32), None, fx=K, fy=K, interpolation=2), (0, 0), 1.6); cs, hi = cv2.findContours((b > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    def smooth(c):
        c = c[:, 0].astype(np.float64); p = np.vstack([c[-4:], c, c[:4]]); p = np.stack([np.convolve(p[:, i], np.ones(5) / 5, 'same') for i in (0, 1)], 1)[4:-4]; return cv2.approxPolyDP(np.float32(p)[:, None], .55, True)[:, 0] / K
    for i, c in enumerate(cs):
        if hi[0][i][3] >= 0 or cv2.contourArea(c) < 400: continue
        ho = []; j = hi[0][i][2]
        while j >= 0:
            if cv2.contourArea(cs[j]) > 200: ho.append(smooth(cs[j]).round(2).tolist())
            j = hi[0][j][0]
        out.append({'c': k, 'p': smooth(c).round(2).tolist(), 'h': ho})
xs = sorted((min(p[0] for p in o['p']), max(p[0] for p in o['p']), o['c'], len(o['p']), len(o['h'])) for o in out); print(l.shape, [(round(q[0]), round(q[1]), q[2][0], q[3], q[4]) for q in xs]); meta['logo'] = {'w': l.shape[1], 'h': l.shape[0], 's': out}; json.dump(meta, open(O + 'meta.json', 'w')); print(B)
# dawn sky: the film's own sunrise plate with its sun moved down behind the letters
p = cv2.imread('assets/plates/09C.png').astype(np.float32)[:871]; h, w = p.shape[:2]; side = np.repeat(cv2.GaussianBlur((p[:, :40].mean(1, keepdims=True) + p[:, -40:].mean(1, keepdims=True)) / 2, (1, 41), 0), w, 1); yy, xx = np.mgrid[:h, :w].astype(np.float32)
cx, cy = w * .455, h * .905; r = np.hypot(xx - cx, yy - cy); g = side * 1.1 + np.float32([26, 14, 4]); lo = np.clip((yy / h - .45) / .55, 0, 1)[..., None] ** 1.6; g = g * (1 - lo * .5) + np.float32([52, 142, 255]) * lo * .5; g += (np.exp(-np.maximum(r - 58, 0) / 26) * .30 + np.exp(-r / 150) * .42)[..., None] * np.float32([6, 84, 215]); d = np.clip((58 - r) / 1.2, 0, 1)[..., None]; t = np.clip((yy - cy + 58) / 116, 0, 1)[..., None]; g = np.clip(g, 0, 255) * (1 - d) + (np.float32([150, 248, 255]) * (1 - t) + np.float32([40, 196, 255]) * t) * d
cv2.imwrite(O + 'dawn.jpg', np.clip(g + np.random.default_rng(1).normal(0, 1.8, g.shape), 0, 255), [1, 96])
