"""Still frames of the night look. python3 -I tools/look.py fleet|india|ring|end FONT OUT.png"""
import cv2, json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1350; X = 'video/public/x/'; rng = np.random.default_rng(4); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
FONTS = {  # headline file, small-text file, headline scale, tracking, upper case
 'A': ('outfit-800', 'outfit-500', 1.0, -.02, 0), 'B': ('bebas-neue-400', 'bebas-neue-400', 1.22, .0, 1), 'C': ('saira-extra-condensed-800', 'saira-extra-condensed-700', 1.14, -.005, 0),
 'D': ('krona-one-400', 'outfit-500', .80, -.04, 0), 'E': ('bodoni-moda-700', 'bodoni-moda-600', 1.04, -.01, 0), 'F': ('big-shoulders-display-900', 'big-shoulders-display-800', 1.06, .0, 1)}
F = lambda n, s: ImageFont.truetype(f'.work/fonts/{n}.ttf', int(s))
def lerp(a, b, t): return a + (b - a) * t
def glow(im, x, y, r, c, g): d2 = (XX - x) ** 2 + (YY - y) ** 2; im += (np.exp(-d2 / (r * r)) * g)[..., None] * np.float32(c)[::-1] / 255
def streak(im, x, y, l, h, c, g): im += (np.exp(-np.abs(XX - x) / l) * np.exp(-((YY - y) / h) ** 2) * g)[..., None] * np.float32(c)[::-1] / 255
def over(im, rgb, a, x, y, k=1.):
    h, w = a.shape; M = np.float32([[k, 0, x], [0, k, y]]); f = cv2.warpAffine(rgb * a[..., None], M, (W, H), flags=cv2.INTER_AREA if k < .6 else 1); m = cv2.warpAffine(a, M, (W, H), flags=1)[..., None]; im[:] = im * (1 - m) + f; return m[..., 0]
def load(n): i = cv2.imread(X + n, -1).astype(np.float32); return i[..., :3], i[..., 3] / 255
def night(hz=760, amber=1.):
    """Blue-hour sky and mirror water: painted gradient, stars, a low warm band."""
    t = np.clip(YY / hz, 0, 1); sky = np.stack([lerp(34, 92, t ** 1.6), lerp(12, 44, t ** 2), lerp(6, 34, t ** 2.2)], -1)
    b = np.exp(-((hz - YY) / 120) ** 2) * amber * np.exp(-((XX - W * .5) / 620) ** 2); sky += b[..., None] * np.float32([18, 96, 205]); b = np.exp(-((hz - YY) / 34) ** 2) * amber; sky += b[..., None] * np.float32([20, 78, 120])
    st = np.zeros((H, W), np.float32); n = 900; st[rng.integers(0, hz - 60, n), rng.integers(0, W, n)] = rng.random(n) ** 4 * 255; sky += (cv2.GaussianBlur(st, (0, 0), .8) * 3.2 * np.clip(1 - YY / (hz * .9), 0, 1))[..., None] * np.float32([1, .93, .88])
    return sky
def water(im, hz, k=.62):
    """Everything above the horizon mirrored, broken up by ripples and darkening toward the viewer."""
    d = np.maximum(YY - hz, 0); n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=30, sigmaY=2.4); n /= n.std(); n2 = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=3); n2 /= n2.std()
    m = cv2.remap(im, XX + n * (1 + d * .012), np.clip(2 * hz - YY + n * (1.5 + d * .05), 0, hz - 1), 1, borderMode=cv2.BORDER_REFLECT); m = np.where((YY > hz)[..., None], cv2.GaussianBlur(m, (0, 0), sigmaX=2.5, sigmaY=9), m); m = m * (k * np.clip(1 - d / 1300, .3, 1))[..., None] * (1 + .10 * n2)[..., None]; im[hz:] = m[hz:]
def text(im, s, font, size, x, y, c=(255, 255, 255), track=0., anchor='l', bloom=0., bc=(255, 150, 60), mask_only=False):
    f = F(font, size); w = sum(f.getlength(ch) for ch in s) + track * size * (len(s) - 1); x0 = x - (w / 2 if anchor == 'm' else w if anchor == 'r' else 0); L = Image.new('L', (W, H)); d = ImageDraw.Draw(L); px = x0
    for i, ch in enumerate(s): d.text((px, y), ch, font=f, fill=255, anchor='ls'); px += f.getlength(s[i:i + 2]) - f.getlength(s[i + 1:i + 2]) + track * size
    a = np.asarray(L, np.float32) / 255
    if mask_only: return a
    if bloom:
        for r, g in ((10, .5), (40, .42), (110, .5)): im += cv2.GaussianBlur(a, (0, 0), r)[..., None] * np.float32(bc)[::-1] * g * bloom
    im[:] = im * (1 - a[..., None]) + np.float32(c)[::-1] * a[..., None]
GR = {'xcmg-xca900l8-1': .815, 'demag-ac-435': .975}
LAMP = {'demag-ac-335': [(408, 168)], 'demag-ac-400': [(100, 195), (205, 208)], 'demag-ac-435': [(350, 210), (420, 203)], 'grove-gmk-6300l': [(65, 224), (170, 226)], 'grove-gmk-6400': [(92, 285), (210, 288)], 'sac-1600s-c7': [(123, 306), (270, 308)], 'sany-sac-3500s': [(93, 213), (188, 219)], 'sany-sac-7000s': [(97, 290), (228, 296)], 'tadano-atf-220g-5': [(110, 180), (172, 188)], 'terex-ac-100-4': [(95, 215), (181, 219)], 'terex-ac-160-2': [(113, 226), (240, 226)], 'xcmg-xca900l8-1': [(163, 178), (200, 190)], 'zat2600v853n': [(182, 300), (310, 318)], 'zoomilion-zat2200v8': [(147, 254), (220, 258)]}
def truck(im, n, w, x, g, lit=.42, lamp=1.):
    """A fleet crane at night: keeps its own paint, dimmed and cooled, warm light from behind, headlights on. g = ground line."""
    rgb, a = load(f'f_{n}.png'); k = w / rgb.shape[1]; G = GR.get(n, 1.) * rgb.shape[0]; y = g - G * k; c = rgb * np.float32([1.12, .95, .88]) * lit; h = np.linspace(1.12, .72, rgb.shape[0])[:, None, None]; c = c * h
    e = np.clip(a - np.roll(a, 3, 0), 0, 1); e = cv2.GaussianBlur(e, (0, 0), 1.); c = c + e[..., None] * np.float32([50, 140, 255]) * .9
    q = np.clip((YY - g + 6) / 26, 0, 1) * np.clip(1 - np.abs(XX - x - w * .52) / (w * .5), 0, 1) ** .5 * np.clip(1 - (YY - g) / (w * .06), 0, 1); im *= (1 - .75 * q)[..., None]
    rm = cv2.warpAffine(c * a[..., None], np.float32([[k, 0, x], [0, -k, g + G * k - 4]]), (W, H), flags=1); ra = cv2.warpAffine(a, np.float32([[k, 0, x], [0, -k, g + G * k - 4]]), (W, H), flags=1)
    rm, ra = [cv2.GaussianBlur(v, (0, 0), sigmaX=2.2, sigmaY=5) for v in (rm, ra)]; fa = np.clip(1 - (YY - g) / (w * .42), 0, 1) * .5; im[:] = im * (1 - (ra * fa)[..., None]) + rm * fa[..., None]
    over(im, np.clip(c, 0, 255), a, x, y, k); u = w / 520
    for lx, ly in LAMP[n]:
        px, py = x + lx * u, y + ly * u; s = w / 700
        glow(im, px, py, 7 * s, (255, 250, 235), 420 * lamp); glow(im, px, py, 26 * s, (255, 225, 170), 150 * lamp); glow(im, px, py, 95 * s, (255, 190, 110), 42 * lamp); streak(im, px, py, 95 * s, 2.2 * s, (255, 215, 160), 90 * lamp)
        r = np.exp(-((XX - px) / (9 * s + 3)) ** 2) * np.clip((YY - g) / 8, 0, 1) * np.exp(-np.maximum(YY - g, 0) / (130 * s)) * 135 * lamp; im += r[..., None] * np.float32([120, 195, 255]) / 255
TEXT = []; PATCH = []
def late(*a, **k): TEXT.append((a, k))
def finish(im, p):
    b = cv2.GaussianBlur(np.clip(im - 205, 0, 400), (0, 0), 16); im = im + b * .5; v = 1 - .30 * (((XX - W / 2) / W) ** 2 + ((YY - H / 2) / H) ** 2) * 1.6; im = np.where(im > 190, 190 + 65 * (1 - np.exp(-(im - 190) / 65)), im) * v[..., None] + rng.normal(0, 1.3, (H, W, 1))
    for a, c in PATCH: im = im * (1 - a[..., None]) + c * a[..., None]
    for a, k in TEXT: text(im, *a, **k)
    cv2.imwrite(p, np.clip(im, 0, 255).astype(np.uint8))
def fleet(ft):
    big, small, k, tr, up = FONTS[ft]; hz = 566; im = night(hz, 1.0); C = (lambda s: s.upper() if up else s)
    text(im, '35', big, 540 * k, W / 2, hz - 22, (255, 246, 232), tr, 'm', bloom=.85); water(im, hz)
    names = ['terex-ac-160-2', 'demag-ac-335', 'grove-gmk-6300l', 'zoomilion-zat2200v8', 'sany-sac-3500s', 'tadano-atf-220g-5', 'grove-gmk-6400', 'zat2600v853n', 'demag-ac-400', 'sac-1600s-c7', 'terex-ac-100-4', 'demag-ac-435', 'sany-sac-7000s']; i = 0
    for g, w, xs, l in ((588, 128, range(-40, 1080, 120), .34), (622, 200, range(-90, 1080, 190), .40), (690, 320, (-130, 170, 480, 790), .48), (800, 470, (-250, 170, 640), .54)):
        for x in xs: truck(im, names[i % 13], w, x, g, l, .55 if w < 210 else .8); i += 1
    truck(im, 'xcmg-xca900l8-1', 1104, -8, 1078, .84, 1.0)
    m = 1.25 if up or ft == 'C' else 1; late(C('cranes in the fleet'), small, 84 * m, 70, 1212, track=.01 * up); late(C('2 new in 2026'), small, 84 * m, 70, 1306, (255, 170, 84), track=.01 * up)
    return im
def india(ft):
    big, small, k, tr, up = FONTS[ft]; C = (lambda s: s.upper() if up else s); J = json.load(open('assets/india_official.geojson')); gs = [f['geometry'] for f in J['features']]
    rings = sorted([np.array(p[0]) for g in gs for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'])], key=len, reverse=True)
    CITY = [(28.6, 77.2, 3), (19.1, 72.9, 3), (13.1, 80.2, 2.6), (22.6, 88.4, 2.6), (12.97, 77.6, 2.8), (17.4, 78.5, 2.6), (23.0, 72.6, 2.4), (18.5, 73.9, 2), (26.9, 75.8, 1.8), (26.85, 80.9, 1.8), (21.15, 79.1, 1.6), (22.8, 86.2, 1.7), (25.6, 85.1, 1.5), (23.3, 77.4, 1.5), (21.2, 72.8, 1.6), (11.0, 77.0, 1.6), (9.95, 76.3, 1.5), (17.7, 83.3, 1.5), (20.3, 85.8, 1.5), (30.7, 76.8, 1.5), (31.6, 74.9, 1.2), (34.1, 74.8, 1), (26.15, 91.7, 1.4), (32.7, 74.9, 1), (22.3, 70.8, 1.2), (15.4, 75.0, 1), (8.5, 76.95, 1.1), (9.9, 78.1, 1.1), (23.8, 91.3, .8), (24.8, 93.9, .7), (27.5, 95.0, .8), (25.3, 82.97, 1.3), (30.3, 78.0, 1), (26.45, 74.6, .8), (26.3, 73.0, 1), (24.6, 73.7, .9), (16.5, 80.6, 1.2), (21.25, 81.6, 1.2), (23.35, 85.3, 1.2), (34.15, 77.6, .5), (15.3, 74.0, .9), (12.9, 74.85, 1), (22.7, 75.85, 1.3), (23.2, 69.7, .9)]
    asp = np.cos(np.radians(22)); f = 1580.; pitch = np.radians(50); cam = np.array([82.4 * asp, 1.5]); hgt = 30.
    def proj(lon, lat, z=0.):                     # looking north over a map laid flat on the ground
        x = lon * asp - cam[0]; y = lat - (cam[1] - 12); zc = y * np.cos(pitch) + (hgt - z) * np.sin(pitch); v = -(y * np.sin(pitch)) + (hgt - z) * np.cos(pitch); return W / 2 + f * x / zc, 905 + f * v / zc, zc
    im = np.zeros((H, W, 3), np.float32) + np.float32([26, 11, 7]) * np.clip(YY / H, .25, 1)[..., None]
    n = 260000; lo = rng.uniform(68, 97.5, n); la = rng.uniform(6.5, 37.2, n); rs = np.zeros((1600, 1500), np.uint8)
    for q in rings: cv2.fillPoly(rs, [np.int32((q - [68, 6.5]) * 50)], 1)
    inside = rs[np.int32((la - 6.5) * 50).clip(0, 1599), np.int32((lo - 68) * 50).clip(0, 1499)] > 0
    den = np.full(n, .10); 
    for a, b, w in CITY: d2 = ((la - a) ** 2 + ((lo - b) * asp) ** 2); den += w * (.9 * np.exp(-d2 / .06) + .16 * np.exp(-d2 / .9) + .05 * np.exp(-d2 / 6))
    keep = inside & (rng.random(n) < den * .62); lo, la, den = lo[keep], la[keep], den[keep]; px, py, zc = proj(lo, la); hue = rng.random(len(lo)); layer = np.zeros((H * 2, W * 2, 3), np.float32)
    g = rng.random(len(lo)) ** 2 * .75 + .25 + np.minimum(den, 2) * .35
    ok = (px > 1) & (px < W - 2) & (py > 1) & (py < H - 2); ix, iy = (px[ok] * 2).astype(int), (py[ok] * 2).astype(int); col = np.stack([lerp(70, 205, hue ** 3), lerp(158, 232, hue ** 3), np.full(len(hue), 255.)], 1)[ok] * g[ok, None] * 1.5
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): np.add.at(layer, (iy + dy, ix + dx), col * .8)
    layer = cv2.resize(layer, (W, H), interpolation=cv2.INTER_AREA); mask = np.zeros((H, W), np.uint8); line = np.zeros((H * 2, W * 2), np.uint8)
    for q in rings:
        a, b, _ = proj(q[:, 0], q[:, 1]); P = np.int32(np.c_[a, b] * 8); cv2.fillPoly(mask, [P], 255, cv2.LINE_AA, 3); cv2.polylines(line, [P * 2], True, 255, 3, cv2.LINE_AA, 3)
    m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 1); im += m[..., None] * np.float32([44, 26, 20]); ln = cv2.resize(line, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    im += cv2.GaussianBlur(ln, (0, 0), 14)[..., None] * np.float32([30, 120, 255]) * 2.6 + cv2.GaussianBlur(ln, (0, 0), 4)[..., None] * np.float32([40, 140, 255]) * 1.1 + ln[..., None] * np.float32([140, 205, 255]) * .95
    im += layer * 1.1 + cv2.GaussianBlur(layer, (0, 0), 5) * 1.3 + cv2.GaussianBlur(layer, (0, 0), 24) * 1.5
    for a, b, w in sorted(CITY, key=lambda c: -c[0]):       # a beam of light from every hub
        if w < 1.15: continue
        x, y, z = proj(b, a); L = 96 * w * 34 / z; bw = 1.5 + w * .7; t = np.clip((y - YY) / L, 0, 1); im += (np.exp(-((XX - x) / bw) ** 2) * (YY <= y) * (1 - t) ** 1.4 * 235)[..., None] * np.float32([95, 185, 255]) / 255; im += (np.exp(-((XX - x) / (bw * 5)) ** 2) * (YY <= y) * (1 - t) ** 1.6 * 55)[..., None] * np.float32([40, 130, 255]) / 255; glow(im, x, y, 6 * w, (255, 225, 180), 200); glow(im, x, y, 24 * w, (255, 140, 50), 60)
    late(C('Pan India'), big, 196 * k, W / 2, 232, track=tr, anchor='m'); return im
def ring(ft):
    big, small, k, tr, up = FONTS[ft]; C = (lambda s: s.upper() if up else s); hz = 1010; im = night(hz, .8); cx, cy, R = W / 2, 560, 420
    on = round(365 * .9); core = np.zeros((H * 2, W * 2, 3), np.float32)
    for i in range(365):
        t = 2 * np.pi * i / 365; c, sn = np.sin(t), -np.cos(t); l = i < on
        for q in (0,): cv2.line(core, (int((cx + c * (R - 26)) * 2), int((cy + sn * (R - 26)) * 2)), (int((cx + c * (R + 26)) * 2), int((cy + sn * (R + 26)) * 2)), (120, 205, 255) if l else (74, 52, 44), 7 if l else 5, cv2.LINE_AA)
    core = cv2.resize(core, (W, H), interpolation=cv2.INTER_AREA); warm = core * (core[..., 2:] > 90); im += core
    for r_, g in ((8, .9), (34, .9), (110, 1.1)): im += cv2.GaussianBlur(warm, (0, 0), r_) * np.float32([.35, .7, 1.25]) * g
    water(im, hz, .7)
    for flip in (0, 1):                    # the real red crane, standing under the ring
        i = cv2.imread(X + 'o_cN.png', -1).astype(np.float32); ys, xs = np.where(i[..., 3] > 40); i = i[ys.min():ys.max(), xs.min():xs.max()]; i = i[:, ::-1] if flip else i; K = 330 / i.shape[0]; x = -24 if flip else W + 24 - i.shape[1] * K; a = i[..., 3] / 255; c = i[..., :3] * .8
        e = cv2.GaussianBlur(np.clip(a - np.roll(a, -4 if flip else 4, 1), 0, 1), (0, 0), 1.2); c = c + e[..., None] * np.float32([60, 150, 255]); over(im, np.clip(c, 0, 255), a, x, hz + 26 - i.shape[0] * K, K)
        rx = cv2.warpAffine(c * a[..., None], np.float32([[K, 0, x], [0, -K, hz + 20 + i.shape[0] * K]]), (W, H)); ra = cv2.warpAffine(a, np.float32([[K, 0, x], [0, -K, hz + 20 + i.shape[0] * K]]), (W, H)); rx, ra = [cv2.GaussianBlur(v, (0, 0), sigmaX=2, sigmaY=6) for v in (rx, ra)]; f = ((YY > hz + 22) * .5)[..., None]; im[:] = im * (1 - ra[..., None] * f) + rx * f
    m = 1.25 if up or ft == 'C' else 1
    bb = F(big, 268 * k).getbbox('9', anchor='ls'); base = cy + 8 - bb[1] / 2; late(C('Cranes at work'), small, 80 * m, cx, base + bb[1] - 44, anchor='m', track=.01 * up); late('90%', big, 268 * k, cx, base, anchor='m', track=tr); late(C('of the year'), small, 80 * m, cx, base + 44 + 60 * (1.12 if up else 1), (255, 170, 84), anchor='m', track=.01 * up); return im
def end(ft):
    big, small, k, tr, up = FONTS[ft]; C = (lambda s: s.upper() if up else s); hz = 1062; im = night(hz, 1.15); g = 1118
    c = cv2.imread('.work/c11/full.jpg').astype(np.float32); a = cv2.imread('.work/c11/assets/masks/full.png', 0).astype(np.float32) / 255; a[1240:, 910:] = 0; a[:330, 838:] = 0; a[1200:1332, 832:] = 0; a = np.clip((a - .35) / .5, 0, 1); K = .77; ox, oy = 540 - 806 * K, g - 1424 * K
    glow(im, 560, hz + 10, 420, (255, 130, 40), 120)
    c = c * np.float32([.74, .64, .68]); lum = np.linspace(.75, 1.15, c.shape[0])[:, None, None]; c = c * lum
    for sh, w in ((3, 1.0), (-3, .55)): e = cv2.GaussianBlur(np.clip(a - np.roll(a, sh, 1), 0, 1), (0, 0), 1.1); c = c + e[..., None] * np.float32([70, 160, 255]) * w
    water(im, hz, .75); over(im, np.clip(c, 0, 255), a, ox, oy, K)
    M = np.float32([[K, 0, ox], [0, -K, 2 * g - oy - 6]]); rx, ra = cv2.warpAffine(c * a[..., None], M, (W, H)), cv2.warpAffine(a, M, (W, H)); rx, ra = [cv2.GaussianBlur(v, (0, 0), sigmaX=2, sigmaY=6) for v in (rx, ra)]; f = ((YY > g - 4) * .55)[..., None]; im[:] = im * (1 - ra[..., None] * f) + rx * f
    L = cv2.imread(X + 'logo.png', -1).astype(np.float32); lw = 900; k2 = lw / L.shape[1]; L = cv2.resize(L, None, fx=k2, fy=k2, interpolation=cv2.INTER_AREA); lh = L.shape[0]; lx, ly = (W - lw) // 2, 520; la = np.zeros((H, W), np.float32); lo = la.copy(); la[ly:ly + lh, lx:lx + lw] = L[..., 3] / 255; lo[ly:ly + lh, lx:lx + lw] = (L[..., 2] > L[..., 0] + 30)
    def ln(x0, y0, x1, y1, w, col): m = np.zeros((H, W), np.uint8); cv2.line(m, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), 255, w, cv2.LINE_AA, 3); m = m[..., None] / 255.; im[:] = im * (1 - m) + np.float32(col)[::-1] * m
    hx, by = 540, ly + 74
    hk, ha = load('i_hook.png'); ys, xs = np.where(ha > .5); hk, ha = hk[ys.min():ys.max(), xs.min():xs.max()], ha[ys.min():ys.max(), xs.min():xs.max()]; top = int(hk.shape[0] * .69); hk, ha = hk[top:], ha[top:]; hs = 124 / hk.shape[0]
    for d in (-7, 7): ln(hx + d, oy + 40 * K, hx + d, 300, 2, (96, 88, 92))
    for x in (lx + 150, lx + lw - 150): ln(hx, 384, x, by, 4, (34, 30, 40)); ln(hx, 382, x, by - 2, 1, (225, 160, 110))
    over(im, hk * .8, ha, hx - ha.shape[1] * hs / 2, 270, hs); ln(lx + 8, by, lx + lw - 8, by, 26, (30, 28, 40)); ln(lx + 8, by - 12, lx + lw - 8, by - 12, 2, (210, 150, 104))
    for r_, q in ((12, .8), (46, .8), (120, .9)): im += cv2.GaussianBlur(la, (0, 0), r_)[..., None] * np.float32([70, 150, 255]) * q
    for i in range(9, 0, -1): sh = np.roll(np.roll(la, i, 0), i // 2, 1)[..., None]; im[:] = im * (1 - sh) + np.float32([26, 34, 62]) * (1 + (9 - i) * .12) * sh
    face = np.float32([246, 251, 255]) * (1 - lo[..., None]) + np.float32([36, 116, 255]) * lo[..., None]; im[:] = im * (1 - la[..., None]) + face * la[..., None]; PATCH.append((la, face))
    q = cv2.remap(la, XX + 3 * np.sin(YY * .5), np.clip(2 * hz - YY, 0, H - 1), 1) * (YY > hz); im += cv2.GaussianBlur(q, (0, 0), sigmaX=6, sigmaY=16)[..., None] * np.float32([110, 180, 255]) * .55
    m = 1.25 if up or ft == 'C' else 1; late(C('See you'), small, 104 * m, 566, 830, track=.01 * up); late(C('in 2027'), small, 104 * m, 566, 830 + 108, (255, 176, 92), track=.01 * up); return im
def sky(ft): hz = 1010; im = night(hz, 1.1); glow(im, 540, hz, 420, (255, 130, 40), 110); water(im, hz, .75); return im
if __name__ == '__main__': finish(globals()[sys.argv[1]](sys.argv[2]), sys.argv[3])
