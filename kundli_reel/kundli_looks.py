"""Background options (behind the phone) and score-display options for the Kundli reel.
bg(style, t) -> float32 HxWx3 image;  score(style, img, n, t, a) draws the 'n/36 · Good Match' display above the phone."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
MAROON = (122, 22, 52); DEEPM = (58, 8, 26); GOLD = (232, 176, 86); GOLD2 = (255, 222, 150); CREAM = (255, 246, 236)
CG = "CormorantGaramond-Italic[wght].ttf"

_f = {}
def F(name, size, w=None):
    k = (name, size, w)
    if k not in _f:
        f = ImageFont.truetype(os.path.join(FONTS, name), size)
        if w is not None: f.set_variation_by_axes([w])
        _f[k] = f
    return _f[k]

def to_f(im): return np.asarray(im).astype(np.float32) / 255
def vgrad(c0, c1, h=H, w=W, gamma=1.0):
    t = (np.linspace(0, 1, h) ** gamma)[:, None, None]
    return (np.array(c0) / 255 * (1 - t) + np.array(c1) / 255 * t) * np.ones((1, w, 1))
def radial(c_in, c_out, cx=W / 2, cy=H * .45, r=1100, gamma=1.3):
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** gamma
    return np.array(c_in, np.float32) / 255 * (1 - d[..., None]) + np.array(c_out, np.float32) / 255 * d[..., None]

def mandala(size, col, alpha=255, rings=7, petals=24, lw=3):
    s = 2; S = size * s; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
    for k in range(1, rings + 1):
        r = S / 2 * k / rings * .98
        d.ellipse((c - r, c - r, c + r, c + r), outline=col + (alpha,), width=lw * s)
        n = petals if k % 2 else petals // 2
        for j in range(n):
            a = 2 * math.pi * j / n + (k % 2) * math.pi / n
            r0 = S / 2 * (k - 1) / rings * .98; pr = (r - r0) * .5
            px, py = c + (r0 + pr) * math.cos(a), c + (r0 + pr) * math.sin(a)
            d.ellipse((px - pr * .55, py - pr * .95, px + pr * .55, py + pr * .95), outline=col + (int(alpha * .8),), width=max(1, lw * s - 2))
    return to_f(im.resize((size, size), Image.LANCZOS))

def kundli_grid(w, h, col, alpha=255, lw=4):
    """North-Indian kundli chart line pattern."""
    s = 2; im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); L = lw * s; C = col + (alpha,)
    d.rectangle((L, L, w * s - L, h * s - L), outline=C, width=L)
    d.line((0, 0, w * s, h * s), fill=C, width=L); d.line((w * s, 0, 0, h * s), fill=C, width=L)
    d.polygon([(w * s / 2, 0), (w * s, h * s / 2), (w * s / 2, h * s), (0, h * s / 2)], outline=C, width=L)
    return to_f(im.resize((w, h), Image.LANCZOS))

def comp(base, lay, cx, cy, a=1.0, add=False):
    h, w = lay.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xa >= xb or ya >= yb: return
    l = lay[ya - y0:yb - y0, xa - x0:xb - x0]; al = l[..., 3:4] * a
    if add: base[ya:yb, xa:xb] += l[..., :3] * al
    else: base[ya:yb, xa:xb] = base[ya:yb, xa:xb] * (1 - al) + l[..., :3] * al

def rotate(lay, ang):
    h, w = lay.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    return cv2.warpAffine(lay, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

RNG = np.random.default_rng(11); DOTS = RNG.random((90, 5))
def sparkle(img, t, col=(1, .85, .55), k=1.0, up=True):
    for px, py, ps, pv, ph in DOTS:
        y = (py * H - (t * (25 + 60 * pv) if up else 0)) % H; x = px * W + 14 * math.sin(t * (.5 + pv) + ph * 6)
        r = 1.5 + ps * 3; a = k * (.3 + .7 * (.5 + .5 * math.sin(t * (2 + 2 * pv) + ph * 9)))
        x0, x1, y0, y1 = int(x - 4 * r), int(x + 4 * r) + 1, int(y - 4 * r), int(y + 4 * r) + 1
        if x0 < 0 or y0 < 0 or x1 >= W or y1 >= H: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[..., None]
        img[y0:y1, x0:x1] += g * a * np.array(col, np.float32)

def petal(size, col):
    s = 3; im = Image.new("RGBA", (size * s, size * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((size * s * .3, 0, size * s * .7, size * s), fill=col + (230,))
    return to_f(im.resize((size, size), Image.LANCZOS))

# ------------------------------------------------------------------------------------------------ backgrounds
BG_NAMES = {
    1: "Ivory & gold mandala (light)",
    2: "Maroon velvet + gold mandala",
    3: "Warm bokeh lights",
    4: "Midnight blue + gold wheel",
    5: "Blush pink with falling petals",
    6: "Champagne gold light rays",
    7: "Blurred couple, maroon tint",
    8: "Maroon + gold kundli lines",
}
_cache = {}
def bg(style, t, clip_frame=None):
    if style == 1:
        if 1 not in _cache:
            b = radial((255, 251, 244), (243, 226, 200), r=1300)
            _cache[1] = (b, mandala(1500, (214, 168, 96), 120, lw=2))
        b, m = _cache[1]; img = b.copy(); comp(img, rotate(m, t * 3), W / 2, H * .5, .55)
        sparkle(img, t, (0.85, .6, .25), .25); return img
    if style == 2:
        if 2 not in _cache:
            b = radial((128, 24, 56), (40, 5, 18), r=1250)
            _cache[2] = (b, mandala(1600, GOLD, 70, lw=2))
        b, m = _cache[2]; img = b.copy(); comp(img, rotate(m, -t * 2.5), W / 2, H * .5, .6, add=True); sparkle(img, t, k=.6); return img
    if style == 3:
        if 3 not in _cache:
            rng = np.random.default_rng(3); im = Image.new("RGB", (W // 2, H // 2), (30, 12, 10)); d = ImageDraw.Draw(im, "RGBA")
            for _ in range(140):
                x, y, r = rng.random() * W / 2, rng.random() * H / 2, 10 + rng.random() * 45
                c = [(255, 190, 110), (255, 150, 90), (255, 220, 160), (240, 120, 120)][rng.integers(4)]
                d.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(60 + rng.random() * 110),))
            b = cv2.resize(cv2.GaussianBlur(to_f(im), (0, 0), 7), (W, H)); _cache[3] = b * radial((255, 255, 255), (150, 120, 120), r=1200)
        img = cv2.warpAffine(_cache[3], cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1.06 + .03 * math.sin(t * .3)), (W, H), borderMode=cv2.BORDER_REFLECT)
        return img.astype(np.float32)
    if style == 4:
        if 4 not in _cache:
            b = radial((28, 36, 78), (6, 8, 24), r=1300)
            rng = np.random.default_rng(5)
            for _ in range(500):
                x, y = int(rng.random() * W), int(rng.random() * H); b[y:y + 2, x:x + 2] += .25 + rng.random() * .5
            w = mandala(1300, GOLD, 120, rings=4, petals=12, lw=3)
            _cache[4] = (np.clip(b, 0, 1), w)
        b, w = _cache[4]; img = b.copy(); comp(img, rotate(w, t * 4), W / 2, H * .5, .55, add=True); sparkle(img, t, k=.45); return img
    if style == 5:
        if 5 not in _cache: _cache[5] = (radial((255, 232, 228), (244, 186, 182), r=1300), petal(46, (236, 120, 140)), petal(34, (250, 170, 160)))
        b, p1, p2 = _cache[5]; img = b.copy()
        for i, (px, ps, pv, ph, _) in enumerate(DOTS[:40]):
            y = (pv * H + t * (60 + 60 * ps)) % (H + 100) - 50; x = px * W + 40 * math.sin(t * .8 + ph * 6)
            comp(img, rotate(p1 if i % 2 else p2, t * 40 * (pv - .5) + ph * 360), x, y, .75)
        return img
    if style == 6:
        if 6 not in _cache:
            b = vgrad((255, 236, 200), (214, 160, 92), gamma=1.1)
            yy, xx = np.mgrid[0:H, 0:W]; ang = np.arctan2(yy + 300, xx - W / 2)
            _cache[6] = (b, ang)
        b, ang = _cache[6]; rays = (.5 + .5 * np.sin(ang * 26 + t * .6)) ** 6 * .18
        img = b + rays[..., None] * np.array([1, .9, .7], np.float32); sparkle(img, t, (1, .95, .8), .5); return img.astype(np.float32)
    if style == 7:
        f = clip_frame if clip_frame is not None else np.full((H, W, 3), .5, np.float32)
        f = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 4), (W, H))
        return (f * .55 + np.array(MAROON, np.float32) / 255 * .45 * 1.0).astype(np.float32)
    if style == 8:
        if 8 not in _cache:
            b = radial((110, 20, 48), (44, 6, 20), r=1250)
            g = kundli_grid(1300, 1300, GOLD, 70, lw=3)
            _cache[8] = (b, g)
        b, g = _cache[8]; img = b.copy(); s = 1 + .03 * math.sin(t * .4)
        comp(img, cv2.resize(g, None, fx=s, fy=s), W / 2, H * .52, .7, add=True); sparkle(img, t, k=.5); return img
    raise ValueError(style)

def is_light(style): return style in (1, 5, 6)

# ------------------------------------------------------------------------------------------------ score displays
SCORE_NAMES = {
    1: "Cream card + progress bar",
    2: "Thin gold ring + number",
    3: "Gold seal with ribbon",
    4: "Maroon pill with heart",
    5: "Two profiles joined by a heart",
    6: "36 dots, 29 lit",
    7: "Minimal typography",
}
def _layer(w, h):
    s = 2; return Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)), s
def _done(im, s): return to_f(im.resize((im.size[0] // s, im.size[1] // s), Image.LANCZOS))
def _ctext(d, cx, y, txt, f, fill):
    d.text((cx - f.getlength(txt) / 2, y), txt, font=f, fill=fill)
def _shadow(lay, k=.5, r=14):
    sh = np.zeros_like(lay); sh[..., 3] = cv2.GaussianBlur(lay[..., 3], (0, 0), r) * k
    a = lay[..., 3:4]; out = sh.copy(); out[..., :3] = lay[..., :3]; out[..., 3:4] = a + sh[..., 3:4] * (1 - a); out[..., :3] = lay[..., :3] * a / np.maximum(out[..., 3:4], 1e-6)
    return out

def score_layer(style, n, light=False):
    n = int(round(n)); good = n >= 18; lab = "GOOD MATCH" if n >= 29 else ("" if n < 29 else "")
    lab = "GOOD MATCH"
    txt_dark = MAROON; gold = GOLD
    if style == 1:
        w, h = 760, 250; im, s = _layer(w, h); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), 36 * s, fill=CREAM + (250,), outline=gold + (255,), width=3 * s)
        d.text((44 * s, 30 * s), "GUNA MILAN", font=F("Poppins-SemiBold.ttf", 26 * s), fill=(150, 110, 70, 255))
        d.text((44 * s, 62 * s), f"{n}", font=F(CG, 120 * s, 650), fill=txt_dark + (255,))
        x = 44 * s + F(CG, 120 * s, 650).getlength(f"{n}") + 10 * s
        d.text((x, 118 * s), "/ 36", font=F(CG, 54 * s, 600), fill=(150, 110, 70, 255))
        tw = F("Poppins-SemiBold.ttf", 26 * s).getlength(lab) + 48 * s
        d.rounded_rectangle((w * s - 44 * s - tw, 34 * s, w * s - 44 * s, 82 * s), 24 * s, fill=(46, 140, 90, 255))
        d.text((w * s - 44 * s - tw + 24 * s, 42 * s), lab, font=F("Poppins-SemiBold.ttf", 26 * s), fill=(255, 255, 255, 255))
        bx0, bx1, by = 330 * s, w * s - 44 * s, 170 * s
        d.rounded_rectangle((bx0, by, bx1, by + 20 * s), 10 * s, fill=(236, 220, 200, 255))
        d.rounded_rectangle((bx0, by, bx0 + (bx1 - bx0) * n / 36, by + 20 * s), 10 * s, fill=gold + (255,))
        return _shadow(_done(im, s), .45)
    if style == 2:
        w = h = 330; im, s = _layer(w, h); d = ImageDraw.Draw(im); c = w * s / 2; R = 150 * s
        d.ellipse((c - R, c - R, c + R, c + R), outline=(255, 236, 210, 70), width=6 * s)
        d.arc((c - R, c - R, c + R, c + R), -90, -90 + 360 * n / 36, fill=GOLD2 + (255,), width=10 * s)
        ang = math.radians(-90 + 360 * n / 36); d.ellipse((c + R * math.cos(ang) - 12 * s, c + R * math.sin(ang) - 12 * s, c + R * math.cos(ang) + 12 * s, c + R * math.sin(ang) + 12 * s), fill=(255, 245, 220, 255))
        f = F(CG, 150 * s, 650); col = (MAROON if light else GOLD2) + (255,)
        _ctext(d, c, c - 118 * s, f"{n}", f, col)
        _ctext(d, c, c + 52 * s, "out of 36", F(CG, 40 * s, 600), ((150, 110, 70) if light else CREAM) + (255,))
        lay = _done(im, s)
        w2 = 520; im2, s2 = _layer(w2, 70); d2 = ImageDraw.Draw(im2)
        _ctext(d2, w2 * s2 / 2, 10 * s2, "G O O D   M A T C H", F("Poppins-SemiBold.ttf", 30 * s2), ((122, 22, 52) if light else GOLD2) + (255,))
        lab2 = _done(im2, s2); out = np.zeros((410, 520, 4), np.float32)
        out[0:330, 95:425] = lay; a = lab2[..., 3:4]; out[340:410] = out[340:410] * (1 - a) + lab2 * a
        return out
    if style == 3:
        w, h = 420, 420; im, s = _layer(w, h); d = ImageDraw.Draw(im); c = w * s / 2; R = 150 * s
        # ribbon tails
        d.polygon([(c - 130 * s, c + 60 * s), (c - 150 * s, c + 205 * s), (c - 110 * s, c + 180 * s), (c - 80 * s, c + 205 * s), (c - 60 * s, c + 60 * s)], fill=MAROON + (255,))
        d.polygon([(c + 130 * s, c + 60 * s), (c + 150 * s, c + 205 * s), (c + 110 * s, c + 180 * s), (c + 80 * s, c + 205 * s), (c + 60 * s, c + 60 * s)], fill=MAROON + (255,))
        pts = [(c + (R + (12 * s if k % 2 else 0)) * math.cos(2 * math.pi * k / 48), c + (R + (12 * s if k % 2 else 0)) * math.sin(2 * math.pi * k / 48)) for k in range(48)]
        d.polygon(pts, fill=(214, 160, 76, 255))
        d.ellipse((c - R + 18 * s, c - R + 18 * s, c + R - 18 * s, c + R - 18 * s), fill=(242, 196, 110, 255), outline=(255, 236, 190, 255), width=3 * s)
        d.ellipse((c - R + 34 * s, c - R + 34 * s, c + R - 34 * s, c + R - 34 * s), outline=(170, 112, 40, 255), width=2 * s)
        _ctext(d, c, c - 118 * s, f"{n}", F(CG, 130 * s, 700), (98, 14, 40, 255))
        _ctext(d, c, c + 14 * s, "/ 36 GUNA", F("Poppins-SemiBold.ttf", 24 * s), (98, 14, 40, 255))
        lay = _done(im, s)
        w2 = 420; im2, s2 = _layer(w2, 64); d2 = ImageDraw.Draw(im2)
        d2.rounded_rectangle((40 * s2, 4 * s2, (w2 - 40) * s2, 60 * s2), 10 * s2, fill=MAROON + (255,), outline=GOLD + (255,), width=2 * s2)
        _ctext(d2, w2 * s2 / 2, 14 * s2, "GOOD MATCH", F("Poppins-SemiBold.ttf", 26 * s2), CREAM + (255,))
        lab2 = _done(im2, s2); a = lab2[..., 3:4]; lay[318:382] = lay[318:382] * (1 - a) + lab2 * a
        return _shadow(lay, .5)
    if style == 4:
        w, h = 800, 130; im, s = _layer(w, h); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), h * s // 2, fill=MAROON + (255,), outline=GOLD + (255,), width=3 * s)
        hx, hy, hr = 80 * s, h * s / 2, 30 * s
        d.ellipse((hx - hr, hy - hr * .9, hx, hy + hr * .1), fill=(255, 120, 140, 255)); d.ellipse((hx, hy - hr * .9, hx + hr, hy + hr * .1), fill=(255, 120, 140, 255))
        d.polygon([(hx - hr * .98, hy - hr * .25), (hx + hr * .98, hy - hr * .25), (hx, hy + hr * 1.05)], fill=(255, 120, 140, 255))
        d.text((130 * s, 22 * s), f"{n}", font=F(CG, 86 * s, 700), fill=GOLD2 + (255,))
        x = 130 * s + F(CG, 86 * s, 700).getlength(f"{n}") + 8 * s
        d.text((x, 58 * s), "/36  Gunas matched", font=F("Poppins-SemiBold.ttf", 32 * s), fill=CREAM + (255,))
        tw = F("Poppins-SemiBold.ttf", 22 * s).getlength("GOOD MATCH") + 36 * s
        d.rounded_rectangle((w * s - 30 * s - tw, 42 * s, w * s - 30 * s, 88 * s), 23 * s, fill=(255, 236, 200, 255))
        d.text((w * s - 30 * s - tw + 18 * s, 52 * s), "GOOD MATCH", font=F("Poppins-SemiBold.ttf", 22 * s), fill=MAROON + (255,))
        return _shadow(_done(im, s), .5)
    if style == 5:
        w, h = 820, 330; im, s = _layer(w, h); d = ImageDraw.Draw(im); cy = 110 * s
        for cx, nm, sub in ((150 * s, "Arjun", "Mithun"), (w * s - 150 * s, "Aarti", "Simha")):
            r = 74 * s; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CREAM + (255,), outline=GOLD + (255,), width=5 * s)
            _ctext(d, cx, cy - 58 * s, nm[0], F(CG, 96 * s, 700), MAROON + (255,))
            _ctext(d, cx, cy + 86 * s, nm, F("Poppins-SemiBold.ttf", 30 * s), ((60, 20, 30) if light else CREAM) + (255,))
        d.line((240 * s, cy, w * s - 240 * s, cy), fill=GOLD + (255,), width=4 * s)
        hx, hy, hr = w * s / 2, cy, 64 * s
        d.ellipse((hx - hr, hy - hr * .9, hx, hy + hr * .1), fill=(214, 48, 86, 255)); d.ellipse((hx, hy - hr * .9, hx + hr, hy + hr * .1), fill=(214, 48, 86, 255))
        d.polygon([(hx - hr * .98, hy - hr * .25), (hx + hr * .98, hy - hr * .25), (hx, hy + hr * 1.08)], fill=(214, 48, 86, 255))
        _ctext(d, hx, hy - 42 * s, f"{n}", F(CG, 64 * s, 700), (255, 255, 255, 255))
        _ctext(d, hx, cy + 130 * s, f"{n}/36 GUNAS  ·  GOOD MATCH" if n >= 29 else f"{n}/36 GUNAS", F("Poppins-SemiBold.ttf", 30 * s), ((122, 22, 52) if light else GOLD2) + (255,))
        return _shadow(_done(im, s), .35)
    if style == 6:
        w, h = 560, 400; im, s = _layer(w, h); d = ImageDraw.Draw(im)
        for k in range(36):
            r_, c_ = divmod(k, 9); x = (60 + c_ * 55) * s; y = (30 + r_ * 55) * s; rr = 19 * s
            on = k < n; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(GOLD2 + (255,)) if on else ((150, 110, 70, 90) if light else (255, 236, 210, 55)))
        _ctext(d, w * s / 2, 232 * s, f"{n} / 36", F(CG, 100 * s, 700), (MAROON if light else GOLD2) + (255,))
        _ctext(d, w * s / 2, 350 * s, "GUNAS MATCHED  ·  GOOD MATCH", F("Poppins-SemiBold.ttf", 24 * s), ((122, 22, 52) if light else CREAM) + (255,))
        return _done(im, s)
    if style == 7:
        w, h = 760, 360; im, s = _layer(w, h); d = ImageDraw.Draw(im); col = (MAROON if light else GOLD2) + (255,)
        _ctext(d, w * s / 2, -30 * s, f"{n}", F(CG, 230 * s, 650), col)
        d.line((w * s / 2 - 160 * s, 232 * s, w * s / 2 + 160 * s, 232 * s), fill=GOLD + (255,), width=2 * s)
        _ctext(d, w * s / 2, 246 * s, "out of 36 gunas matched", F(CG, 48 * s, 600), ((90, 40, 50) if light else CREAM) + (255,))
        _ctext(d, w * s / 2, 312 * s, "G O O D   M A T C H", F("Poppins-SemiBold.ttf", 26 * s), (GOLD if light else GOLD2) + (255,))
        return _done(im, s)
    raise ValueError(style)
