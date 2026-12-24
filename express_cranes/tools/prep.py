"""Cuts the plates and the client's crane photos into the layers the film moves. python3 -I tools/prep.py open|hist|india|sites|lift|tank|egg|wind|end|fleet ..."""
import cv2, json, os, sys, numpy as np
from scipy import ndimage as ni
W, H = 1122, 1402; OUT = 'video/public/x/'; os.makedirs(OUT, exist_ok=True)
R = lambda p: cv2.imread(p).astype(np.float32)
P = lambda n: R(f'assets/plates/{n}.png')
def jpg(n, im, q=93): cv2.imwrite(OUT + n + '.jpg', np.clip(im, 0, 255).astype(np.uint8), [1, q])
def png(n, im, a): cv2.imwrite(OUT + n + '.png', np.dstack([np.clip(im, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8))
def poly(sh, pts): m = np.zeros(sh[:2], np.uint8); cv2.fillPoly(m, [np.int32(pts)], 1); return m
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def fill(im, m, grow=9, soft=6, avoid=None):
    """Empty the masked area of a plate: every row is rebuilt from the clean picture either side of the hole."""
    hole = cv2.dilate(m.astype(np.uint8), np.ones((grow, grow))) > 0; b = cv2.blur(im, (25, 5)); o = im.copy(); x = np.arange(im.shape[1])
    for y in np.where(hole.any(1))[0]:
        k = ~cv2.dilate(hole[y:y + 1].astype(np.uint8), np.ones((1, 27)))[0].astype(bool)
        if avoid is not None: k &= ~avoid[y].astype(bool)
        if k.sum() < 5: k = ~hole[y]
        for c in range(3): o[y, hole[y], c] = np.interp(x[hole[y]], x[k], b[y, k, c])
    sm = cv2.GaussianBlur(o, (0, 0), 7); w = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), soft)[..., None]; w = np.where(hole[..., None], np.maximum(w, .0), 0)
    return np.where(hole[..., None], sm * w + o * (1 - w), im) + np.where(hole[..., None], np.random.default_rng(1).normal(0, 1.0, im.shape), 0)
def key(im, bg, lo=16, hi=44, min_area=60):
    a = np.clip((np.abs(im - bg).max(2) - lo) / (hi - lo), 0, 1); s = cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))
    l, n = ni.label(s); z = ni.sum(s, l, range(1, n + 1)); s = np.isin(l, 1 + np.where(z > min_area)[0])
    inv, n2 = ni.label(~s); z2 = ni.sum(~s, inv, range(1, n2 + 1)); small = np.isin(inv, 1 + np.where(z2 < 900)[0]); s = s | small       # pinholes, but not the eye of a hook
    core = ni.binary_erosion(s, iterations=2); return np.maximum(a * cv2.dilate(s.astype(np.uint8), np.ones((3, 3))), core)
def place(img, a, k, ox, oy, flip=False):
    M = np.float32([[k, 0, ox], [0, k, oy]]); s = .35 / k
    if k < .6: a2 = cv2.GaussianBlur(a, (0, 0), s); img = cv2.GaussianBlur(img * a[..., None], (0, 0), s); a = a2
    else: img = img * a[..., None]
    f = cv2.warpAffine(img, M, (W, H), flags=1); m = cv2.warpAffine(a, M, (W, H), flags=1); return f / np.maximum(m, 1e-3)[..., None], m
def mirror(f, m, g, fade=520):
    """Reflection on wet ground: flipped about g, rippled, softer with depth."""
    d = np.maximum(YY - g, 0); mx = XX + (1 + d * .004) * np.sin(YY * .4 + np.sin(XX * .03) * 2) * 1.5; p = cv2.remap(f * m[..., None], mx, 2 * g - YY, 1); q = cv2.remap(m, mx, 2 * g - YY, 1)
    p = cv2.GaussianBlur(p, (0, 0), 1.4); q = cv2.GaussianBlur(q, (0, 0), 1.4); a = q * (YY >= g) * np.clip(1 - d / fade, 0, 1); return p / np.maximum(q, 1e-3)[..., None] * .86, a
def red():
    z = np.load('.work/red_rgba.npz'); a = z['a'].astype(np.float32) / 255; yy, xx = np.mgrid[:a.shape[0], :a.shape[1]].astype(np.float32); w = np.zeros_like(a)
    for px, py, hx, hy, o in ((315, 189, 91, 102, 8), (650, 197, 99, 106, 14), (912, 202, 107, 109, 20), (1158, 208, 115, 113, 28), (1415, 212, 126, 117, 34)):   # true tyre outlines, measured on a 3x enlargement
        cx, cy, A, B, C = 540 + px / 3, 1080 + py / 3, (hx / 3) ** 2, (hy / 3) ** 2, o * hy / 9; X, Y = xx - cx, yy - cy
        q = np.sqrt((B * X * X - 2 * C * X * Y + A * Y * Y) / (A * B - C * C)); w = np.maximum(w, np.clip((1 - q) * 34 + .5, 0, 1))
    low = (yy > 1152) & (xx > 606) & (xx < 1056) & ~((xx > 676) & (xx < 706)) & ~((xx > 812) & (xx < 834) & (yy < 1174)); a = np.where(low, w, np.maximum(a, w))
    return z['img'].astype(np.float32), a
def cut(f, m, g): q = m.copy(); q[int(g) + 6:] = 0; return q
def grade(f, mult, mix=.18, gain=1.0): return (f * (1 - mix) + f.mean(2, keepdims=True) * mix) * np.float32(mult) * gain
def rope(im, a, rows, up):
    """Longer hoist ropes: the clean rows above the block, mirrored upwards."""
    t = np.dstack([im, a * 255])[:rows]; pat = np.vstack([t[::-1], t]); pat = np.tile(pat, (up // len(pat) + 1, 1, 1))[-up:] if up % (2 * rows) == 0 else np.tile(pat, (up // len(pat) + 2, 1, 1))[-up:]; o = np.vstack([pat, np.dstack([im, a * 255])]); return o[..., :3], o[..., 3] / 255
def halves(im, w=513): L = im.copy(); o = im.copy(); o[:, w:2 * w + 1] = L[:, w::-1][:, :w + 1]; o[:, 2 * w + 1:] = L[:, 1:1 + W - 2 * w - 1]; return o

def open_():
    a = halves(P('01A')); r = np.linspace(0, 1, 40)[None, :, None]; a[:, 493:533] = a[:, 492:493] * (1 - r) + a[:, 533:534] * r; jpg('o_a', a + np.random.default_rng(2).normal(0, 1.1, a.shape), 96); jpg('o_close', P('01C'))
    b = P('01B'); hz = 980; base = np.repeat(cv2.GaussianBlur(b[:, :60].mean(1, keepdims=True), (1, 31), 0), W, 1); base[hz:] = np.repeat(b[hz:, :60].mean(1, keepdims=True), W, 1)
    t = a[hz + 5:] - cv2.GaussianBlur(a[hz + 5:], (0, 0), 9); base[hz + 5:] += t * 1.6; jpg('o_b', base + np.random.default_rng(3).normal(0, 1.4, base.shape), 96)
    cx, cy, rr = 512.5, 643, 167.5
    c = int(rr + 6); x0, y0 = int(cx) - c, int(cy) - c; yy, xx = np.mgrid[0:2 * c, 0:2 * c]; png('o_sun', b[y0:y0 + 2 * c, x0:x0 + 2 * c], np.clip(rr - np.hypot(xx + x0 - cx, yy + y0 - cy) + .5, 0, 1))
    y1 = int(cy - rr) + 22; reg = b[340:y1, 400:630]; sm = cv2.morphologyEx(reg, cv2.MORPH_CLOSE, np.ones((25, 25))); sm = cv2.GaussianBlur(sm, (0, 0), 6); d = (sm - reg).max(2); tri = poly((H, W), [(490, 340), (536, 340), (538, 405), (600, 497), (425, 497), (488, 405)])[340:y1, 400:630]; hk = np.clip((d - 26) / 40, 0, 1) * tri; hk[:35] = 0; up3 = lambda v: cv2.resize(v, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC); png('o_hook', np.clip(up3(reg * .9), 0, 255), np.clip((up3(cv2.GaussianBlur(hk.astype(np.float32), (0, 0), .6)) - .12) * 1.3, 0, 1)); print('hook rows', np.where(hk[:, 80:150].max(1) > .5)[0][:3] + 340, np.where(hk[25].astype(float) > .5)[0] + 400); print('hook layer at', 400, 340, y1)
    I, A = red(); k = .72; g = 984; ox = 513 - 428.2 * k + 3; f, m = place(I, A, k, ox, g - 1186 * k); print('tip', 516, g - 1103 * k)
    for n, mu in (('o_cN', (.5, .42, .46)), ('o_cD', (.42, .55, 1.02))):
        q = grade(f, mu); png(n, q, cut(q, m, g)); rf, rm = mirror(q, m, g); png(n + 'r', rf, rm * .72)
def hist():
    T, mk = big(); y1, x0, x1 = 4006, 960, 2790; k = .62; im = cv2.resize(T[:y1, x0:x1] * mk[:y1, x0:x1, None], None, fx=k, fy=k, interpolation=3); a = cv2.resize(mk[:y1, x0:x1], None, fx=k, fy=k, interpolation=3)
    im = im / np.maximum(a, 1e-3)[..., None]; im = np.clip((im - 128) * 1.14 + 136, 0, 255) * np.float32([1.02, 1.03, 1.06]); png('h_crane', im, a); print('crane', im.shape)
    c = P('02C'); jpg('h_sky', c); al = np.clip((c[..., 2] - 45) / 110, 0, 1) * np.clip((560 - YY) / 80, 0, 1); png('h_cloud', c + (255 - c) * .12, al); jpg('h_top', P('02D'))
def big():
    T = R('assets/sites/900t_19.jpg'); mk = np.zeros(T.shape[:2], np.float32); low = cv2.imread('assets/masks/900t_low.png', 0).astype(np.float32) / 255; low[2440:, 880:] = 0; low[2560:, :225] = 0; mk[1300:4000, 1900:3120] = low
    sk = cv2.medianBlur(cv2.resize(T[:1700], None, fx=.1, fy=.1, interpolation=3).astype(np.uint8), 31); sk = cv2.resize(sk, (T.shape[1], 1700)).astype(np.float32); up = np.clip((np.abs(T[:1700] - sk).max(2) - 26) / 22, 0, 1)
    up = up * poly((1700, 3120), [(1030, 0), (1300, 60), (2130, 380), (2330, 740), (2400, 1100), (2420, 1700), (1900, 1700), (1840, 900), (1000, 130)]); c = cv2.morphologyEx((up > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5))); up = np.maximum(up, c * .98)
    mk[:1500] = np.where(np.arange(1500)[:, None] < 1300, up[:1500], np.maximum(mk[:1500], up[:1500])); return T, mk
def lift():
    T, mk = big(); k = .275; right = 2760; gx = 3968; g = 1122; ox = W - right * k; f, m = place(T, mk, k, ox, g - gx * k); f = np.clip((f - 128) * 1.12 + 134, 0, 255) * np.float32([1, 1.03, 1.05]); print('tip', 1066 * k + ox, 40 * k + g - gx * k)
    bg = cv2.warpAffine(P('03A'), np.float32([[1.31, 0, -174], [0, 1.31, g - 843 * 1.31 - 14]]), (W, H), borderMode=1); jpg('l_bg', bg); png('l_crane', f, cut(f, m, g + 2)); rf, rm = mirror(f, m, g); png('l_crane_r', rf, rm * .6)
    M = P('10B'); ref = M[:, 1108:1112].mean(1, keepdims=True); mm = np.clip((np.abs(M - ref).max(2) - 30) / 25, 0, 1) * poly(M.shape, [(744, 430), (560, 560), (322, 785), (330, 800), (545, 880), (790, 890), (1000, 840), (1102, 790), (1000, 660), (884, 575)])
    c = ni.binary_fill_holes(cv2.morphologyEx((mm > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15)))).astype(np.float32); c[:505] = 0; mm = np.maximum(mm, c); png('l_mount', M[425:905, 315:1112], mm[425:905, 315:1112])
def india():
    A = P('04A'); m = np.zeros((H, W), np.uint8); m[:365, 440:700] = 1; m |= poly(m.shape, [(480, 340), (660, 340), (660, 500), (1000, 850), (990, 900), (930, 900), (830, 960), (760, 965), (640, 640), (565, 600), (500, 640), (400, 965), (340, 965), (330, 900), (190, 900), (135, 895), (135, 840), (480, 500)]); bg = fill(A, m, 29, 12); jpg('i_bg', bg)
    a = key(A, bg, 22, 60) * cv2.dilate(m, np.ones((9, 9))); hk = a.copy(); hk[524:] = 0; hk *= 1 - poly(m.shape, [(400, 640), (400, 560), (515, 500), (540, 524), (530, 640)]) * 1.0; hk *= 1 - poly(m.shape, [(610, 512), (640, 512), (760, 640), (590, 640), (605, 540)]) * 1.0; png('i_hook', *rope(A[:530, 430:710], hk[:530, 430:710], 58, 928))
    for i, (q, top, end) in enumerate([([(130, 900), (130, 835), (505, 495), (550, 500), (550, 535), (200, 905)], (532, 512), (170, 866)), ([(345, 965), (345, 900), (520, 535), (548, 530), (560, 552), (400, 965)], (546, 545), (372, 936)), ([(585, 535), (612, 525), (815, 900), (815, 965), (755, 965)], (596, 535), (788, 936)), ([(608, 505), (640, 505), (985, 830), (985, 895), (915, 895), (608, 545)], (616, 512), (955, 862))]):
        c = a * poly(m.shape, q); png(f'i_ch{i}', A[480:970, 120:1000], c[480:970, 120:1000])
    # the country as a slab of real terrain, official boundary
    J = json.load(open('assets/india_official.geojson')); gs = [f['geometry'] for f in J['features']] if 'features' in J else [J.get('geometry', J)]; rings = [np.array(p[0]) for g in gs for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'])]
    al = np.vstack(rings); lo, hi = al.min(0), al.max(0); mer = lambda v: np.degrees(np.log(np.tan(np.pi / 4 + np.radians(v) / 2))); S = 2; w = 1180 * S; sc = w / (hi[0] - lo[0]); h = int((mer(hi[1]) - mer(lo[1])) * sc); mk = np.zeros((h, w), np.uint8)
    cv2.fillPoly(mk, [np.int32(np.stack([(r[:, 0] - lo[0]) * sc, (mer(hi[1]) - mer(r[:, 1])) * sc], 1)) for r in rings if len(r) > 5], 255); print('india', lo, hi, w, h)
    tex = cv2.resize(P('04B'), (w, h), interpolation=3); cw, ch = 1000 * S, 860 * S; q = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([[115, 30], [885, 30], [985, 665], [15, 665]]) * S)
    top = cv2.warpPerspective(mk, q, (cw, ch), flags=3).astype(np.float32) / 255; tx = cv2.warpPerspective(tex, q, (cw, ch), flags=3, borderMode=1); rng = np.random.default_rng(4)
    ns = lambda s, a=1: cv2.resize(rng.random((ch // s + 2, cw // s + 2)).astype(np.float32), (cw, ch), interpolation=3) * a
    depth = (cv2.resize(rng.random((1, cw // 60)).astype(np.float32), (cw, 1), interpolation=3) * 60 + cv2.resize(rng.random((1, cw // 16)).astype(np.float32), (cw, 1), interpolation=3) * 45 + 28)[0] * S * .75
    rock = 62 + 60 * ns(22) + 46 * ns(8) + 34 * ns(3); rock = rock[..., None] * np.float32([.62, .8, 1.0]); img = np.zeros((ch, cw, 3), np.float32); A2 = np.zeros((ch, cw), np.float32); K = int(depth.max())
    for d in range(K, 0, -1):
        e = max(0, int(d * .16)); s = cv2.erode(top, np.ones((2 * e + 1, 2 * e + 1))) if e and d % 3 == 0 else (s if e and d < K else top); sh = np.zeros_like(top); sh[d:] = s[:-d]; sh = sh * (depth[None] > d); shade = 1.12 - .75 * d / K; sh3 = sh[..., None]; img = img * (1 - sh3) + rock * shade * sh3; A2 = np.maximum(A2, sh)
    rim = np.clip(top - np.roll(top, 3 * S, 0), 0, 1)[..., None] * .0 + np.clip(top - cv2.erode(top, np.ones((5, 5))), 0, 1)[..., None]; tp = np.clip((tx - 110) * 1.1 + 122, 0, 255); tp = tp + rim * 46; img = img * (1 - top[..., None]) + tp * top[..., None]; A2 = np.maximum(A2, top)
    img = cv2.resize(img * A2[..., None], (cw // S, ch // S), interpolation=3); A3 = cv2.resize(A2, (cw // S, ch // S), interpolation=3); png('i_slab', img / np.maximum(A3, 1e-3)[..., None], A3)
def tank():
    a, b = P('06A'), P('06B'); jpg('t_a', a); jpg('t_b', b); x0, x1, y0, y1 = 220, 606, 340, 1136; edge = np.clip(np.minimum(XX - 224, 603 - XX) / 3, 0, 1); al = edge * (YY > 398) * np.clip((1133 - YY) / 2, 0, 1); png('t_liq', b[y0:y1, x0:x1], al[y0:y1, x0:x1])
    e = np.sqrt(np.clip(1 - ((XX - 413) / 190) ** 2, 0, 1)); s = edge * np.clip((YY - (386 - 29 * e)) / 2, 0, 1) * np.clip((402 - YY) / 3, 0, 1); png('t_top', b[y0:410, x0:x1], s[y0:410, x0:x1])
def egg():
    A, B = P('07A'), P('07B'); m = np.zeros((H, W), np.uint8); m[:1035, 345:785] = 1; ba = fill(A, m, 5); g = B.copy(); m2 = m.copy(); m2[990:1119, 500:625] = 1; bb = fill(g, m2, 5); bb[1119:] = B[1119:]; jpg('e_bg', bb)
    a = key(A, ba, 20, 52) * m; el = np.clip((1 - np.hypot((XX - 563) / 45.5, (YY - 959) / 54)) * 45 + .5, 0, 1); a = np.maximum(a, el); a[1016:] = 0; png('e_hookA', *rope(A[:1040, 340:790], a[:1040, 340:790], 24, 240))
    b = key(B, bb, 20, 52); b[985:] = 0; b[:, :345] = 0; b[:, 785:] = 0; png('e_hookB', *rope(B[:1040, 340:790], b[:1040, 340:790], 24, 240))
    d = np.abs(B - bb).max(2); s = np.zeros((H, W), np.float32); s[1040:1121, 505:620] = np.clip((d[1040:1121, 505:620] - 8) / 14, 0, 1); s = np.maximum(s, ni.binary_fill_holes(s > .5)); png('e_egg', B[1030:1130, 490:640], s[1030:1130, 490:640])
    cp = np.zeros((H, W), np.float32); cp[1117:1275, 490:635] = 1; d2 = (B[..., 2] - B[..., 0] > 60); cp *= ni.binary_fill_holes(d2 & (cp > 0)); png('e_cup', B[1110:1280, 485:640], cv2.GaussianBlur(cp, (0, 0), .7)[1110:1280, 485:640])
def wind():
    A, B = P('08A'), P('08B'); m = poly((H, W), [(285, 0), (320, 0), (322, 400), (545, 295), (550, 345), (345, 490), (325, 790), (280, 790), (268, 490), (30, 335), (40, 305), (285, 420)]); av = np.zeros((H, W), np.uint8); av[:, 530:680] = 1; bg = fill(A, m, 13, avoid=av); bg[:, 552:] = A[:, 552:]; a = key(A, bg, 18, 48) * cv2.dilate(m, np.ones((9, 9))); a[:436] *= 1 - np.clip((14 - np.abs(XX[:436] - 301)) / 3, 0, 1) * (YY[:436] < 436)
    s = 330; png('w_rotor', A[474 - s if 474 > s else 0:474 + s, 0:300 + s], np.where(XX < 556, a, 0)[474 - s:474 + s, 0:300 + s]); sh = 190; ext = np.hstack([bg[:, sh:], bg[:, ::-1][:, :sh]]); jpg('w_bg', ext)
    I, C = red(); k = .97; g = 1240; f, q = place(I, C, k, 597 - sh - 428.2 * k, g - 1186 * k); f = grade(f, (1.0, 1.04, 1.1), .02, 1.1); png('w_crane', f, cut(f, q, g)); rf, rm = mirror(f, q, g); png('w_crane_r', rf, rm * .6); print('tip', 597 - sh, g - 1103 * k)
    far = np.zeros((H, W), np.uint8); far[1000:1167, 25:515] = 1; far[1000:1167, 715:1100] = 1; fb = cv2.GaussianBlur(cv2.medianBlur(B.astype(np.uint8), 41).astype(np.float32), (0, 0), 3); a = np.clip((np.maximum((B - fb).max(2), 0) - 10) / 26, 0, 1) * far; png('w_farL', B[1000:1170, 20:520] * 1.02, a[1000:1170, 20:520]); png('w_farR', B[1000:1170, 710:1110] * 1.02, a[1000:1170, 710:1110]); jpg('w_warm', B)
def end():
    b = P('09C'); I, A = red(); hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); wh = ((hsv[..., 1] < 125 / 255) & (hsv[..., 2] > 130)).astype(np.uint8); reg = np.zeros(A.shape, np.uint8)
    for q in ([(700, 590), (790, 590), (820, 650), (745, 650)], [(845, 760), (890, 750), (1000, 960), (960, 985)], [(632, 1068), (705, 1070), (705, 1082), (632, 1082)]): cv2.fillPoly(reg, [np.int32(q)], 1)
    J = cv2.inpaint(I.astype(np.uint8), cv2.dilate(wh * reg, np.ones((5, 5))), 5, cv2.INPAINT_TELEA).astype(np.float32); k = .575; g = 912; F = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32); cx = 563
    for im, fl in ((I, 0), (J, 1)):
        a = A
        if fl: im, a = im[:, ::-1].copy(), a[:, ::-1].copy()
        t = 428 if not fl else A.shape[1] - 429; f, m = place(im, a, k, (cx - 24 if fl else cx + 24) - t * k, g - 1186 * k); f = grade(f, (.46, .58, 1.04), .12, 1.12); F = F * (1 - m[..., None]) + f * m[..., None]; al = np.maximum(al, m)
    ty = int(g - 1103 * k) + 10; f = F / np.maximum(al, 1e-3)[..., None]; rf, rm = mirror(f, al, g); o = b * (1 - rm[..., None] * .75) + rf * rm[..., None] * .75
    for sx in (-24, 24): cv2.line(o, (cx + sx, ty), (cx + sx, int(599 - np.sqrt(126 ** 2 - sx ** 2)) + 3), (18, 24, 40), 3, cv2.LINE_AA)
    q = cut(f, al, g)[..., None]; o = o * (1 - q) + f * q; jpg('z_end', o, 95); print('end tip', ty)
def base():
    jpg('salt', P('03A')); l = cv2.imread('assets/logo/express-cranes-logo.png', -1); cv2.imwrite(OUT + 'logo.png', cv2.resize(l, (1840, round(1840 * l.shape[0] / l.shape[1])), interpolation=3))
def sites():
    use = ['drive_28', 'web_9', '900t_06', 'web_4', 'drive_03', 'web_13', 'web_12', 'drive_18', 'web_7', 'web_16', 'web_2', 'drive_20', 'web_8', 'web_14', 'drive_01', 'web_17', 'web_6', 'drive_19', 'web_10', 'web_5', '900t_12', 'web_15', 'web_11', 'web_1', 'drive_21']
    for i, n in enumerate(use):
        im = R(f'assets/sites/{n}.jpg'); h, w = im.shape[:2]
        if n == '900t_12': im = im[:1450]; h = 1450
        r = 4 / 5; cw, chh = (w, int(w / r)) if w / h < r else (int(h * r), h); y = int((h - chh) * .45); x = (w - cw) // 2; big_ = i == 0; jpg(f's_{i:02d}', cv2.resize(im[y:y + chh, x:x + cw], (1080, 1350) if big_ else (480, 600), interpolation=3 if big_ and cw < 1080 else 2), 90)
def fleet():
    for p in sorted(os.listdir('.work/fl/assets/masks')):
        n = p[:-4]; im = R(f'assets/cranes/{n}.jpg'); a = cv2.imread(f'.work/fl/assets/masks/{p}', 0).astype(np.float32) / 255; a = np.clip((a - .25) / .6, 0, 1); ys, xs = np.where(a > .5); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        im = im - (1 - a[..., None]) * 255 * .0; im = np.where(a[..., None] < 1, (im - 255 * (1 - a[..., None])) / np.maximum(a[..., None], .2), im); png('f_' + n, im[y0:y1, x0:x1], a[y0:y1, x0:x1]); print(n, x1 - x0, y1 - y0)
for n in sys.argv[1:]: {'open': open_}.get(n, globals().get(n))()
