"""Six redesigned score displays (round 2) for the Kundli reel, drawn for the light ivory background.
layer(style, n) -> float32 RGBA layer; 'GOOD MATCH' only appears once n reaches 29."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
from kundli_looks import F, CG, MAROON, GOLD, GOLD2, CREAM, _layer, _done, _ctext

def _shadow(lay, k=.35, r=14, pad=40):
    h, w = lay.shape[:2]; out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32); out[pad:pad + h, pad:pad + w] = lay
    sh = cv2.GaussianBlur(np.roll(out[..., 3], 8, 0), (0, 0), r) * k; a = out[..., 3:4]
    res = out.copy(); res[..., 3] = a[..., 0] + sh * (1 - a[..., 0])
    res[..., :3] = out[..., :3] * a / np.maximum(res[..., 3:4], 1e-6)
    return res

NAMES = {1: "Match certificate + wax seal", 2: "Guna meter (gauge)", 3: "Two rings, score in the overlap",
         4: "Rubber stamp", 5: "Jharokha arch", 6: "Star line (36 stars)"}
PS = "Poppins-SemiBold.ttf"; BROWN = (150, 105, 62); ROSE = (214, 48, 86); DARK = (70, 22, 34)

def heart(d, cx, cy, r, fill):
    d.ellipse((cx - r, cy - r * .9, cx, cy + r * .1), fill=fill); d.ellipse((cx, cy - r * .9, cx + r, cy + r * .1), fill=fill)
    d.polygon([(cx - r * .98, cy - r * .25), (cx + r * .98, cy - r * .25), (cx, cy + r * 1.05)], fill=fill)

def star4(d, cx, cy, r, fill):
    k = r * .28; d.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], fill=fill)

def layer(style, n):
    n = int(round(n)); good = n >= 29; s = 2
    if style == 1:      # certificate card + wax seal
        w, h = 900, 300; im, s = _layer(w, h); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), 22 * s, fill=(255, 250, 240, 255), outline=GOLD + (255,), width=4 * s)
        d.rounded_rectangle((14 * s, 14 * s, (w - 14) * s, (h - 14) * s), 14 * s, outline=GOLD + (200,), width=1 * s)
        d.text((52 * s, 40 * s), "G U N A   M I L A N   R E P O R T", font=F(PS, 20 * s), fill=BROWN + (255,))
        d.text((48 * s, 74 * s), "Arjun & Aarti", font=F(CG, 92 * s, 650), fill=MAROON + (255,))
        d.line((52 * s, 196 * s, 560 * s, 196 * s), fill=GOLD + (160,), width=2 * s)
        if good: d.text((52 * s, 214 * s), "GOOD MATCH  ·  NO DOSHA", font=F(PS, 26 * s), fill=(40, 120, 80, 255))
        else: d.text((52 * s, 214 * s), "Calculating gunas…", font=F(CG, 34 * s, 600), fill=BROWN + (255,))
        cx, cy, R = (w - 150) * s, h * s / 2, 116 * s
        pts = [(cx + (R + (9 * s if k % 2 else 0)) * math.cos(2 * math.pi * k / 40), cy + (R + (9 * s if k % 2 else 0)) * math.sin(2 * math.pi * k / 40)) for k in range(40)]
        d.polygon(pts, fill=(140, 26, 58, 255))
        d.ellipse((cx - R + 14 * s, cy - R + 14 * s, cx + R - 14 * s, cy + R - 14 * s), outline=(230, 150, 120, 255), width=2 * s)
        _ctext(d, cx, cy - 98 * s, f"{n}", F(CG, 120 * s, 700), GOLD2 + (255,))
        _ctext(d, cx, cy + 40 * s, "/ 36", F(CG, 40 * s, 650), CREAM + (255,))
        return _shadow(_done(im, s), .35)
    if style == 2:      # gauge
        w, h = 760, 340; im, s = _layer(w, h); d = ImageDraw.Draw(im); cx, cy, R, th = w * s / 2, 300 * s, 250 * s, 30 * s
        zones = [(0, 18, (238, 214, 205)), (18, 25, (240, 205, 150)), (25, 33, (226, 168, 80)), (33, 36, (140, 26, 58))]
        for a, b, col in zones:
            d.arc((cx - R, cy - R, cx + R, cy + R), 180 + 180 * a / 36 + .6, 180 + 180 * b / 36 - .6, fill=col + (255,), width=th)
        ang = math.radians(180 + 180 * n / 36); rr = R + 4 * s
        px, py = cx + rr * math.cos(ang), cy + rr * math.sin(ang); nx, ny = math.cos(ang), math.sin(ang)
        tip = (cx + (R - th - 6 * s) * nx, cy + (R - th - 6 * s) * ny); bx, by = px + 22 * s * nx, py + 22 * s * ny
        d.polygon([tip, (bx - 16 * s * ny, by + 16 * s * nx), (bx + 16 * s * ny, by - 16 * s * nx)], fill=MAROON + (255,))
        _ctext(d, cx, cy - 226 * s, f"{n}", F(CG, 136 * s, 700), MAROON + (255,))
        _ctext(d, cx, cy - 44 * s, "out of 36 gunas", F(CG, 40 * s, 600), BROWN + (255,))
        if good:
            f = F(PS, 22 * s); tw = f.getlength("GOOD MATCH") + 40 * s
            d.rounded_rectangle((cx - tw / 2, cy + 6 * s, cx + tw / 2, cy + 40 * s), 17 * s, fill=MAROON + (255,))
            _ctext(d, cx, cy + 10 * s, "GOOD MATCH", f, CREAM + (255,))
        return _done(im, s)
    if style == 3:      # two rings, overlap holds the score
        w, h = 800, 340; im, s = _layer(w, h); cy, R, dx = 140 * s, 128 * s, 82 * s; c1, c2 = w * s / 2 - dx, w * s / 2 + dx
        yy, xx = np.mgrid[0:h * s, 0:w * s]
        in1 = (xx - c1) ** 2 + (yy - cy) ** 2 < R * R; in2 = (xx - c2) ** 2 + (yy - cy) ** 2 < R * R
        a = np.zeros((h * s, w * s, 4), np.uint8); a[in1 | in2] = (255, 246, 232, 235); a[in1 & in2] = ROSE + (255,)
        im = Image.fromarray(a, "RGBA"); d = ImageDraw.Draw(im)
        for c in (c1, c2): d.ellipse((c - R, cy - R, c + R, cy + R), outline=GOLD + (255,), width=4 * s)
        _ctext(d, c1 - 62 * s, cy - 40 * s, "Arjun", F(CG, 52 * s, 650), MAROON + (255,))
        _ctext(d, c2 + 62 * s, cy - 40 * s, "Aarti", F(CG, 52 * s, 650), MAROON + (255,))
        _ctext(d, w * s / 2, cy - 56 * s, f"{n}", F(CG, 78 * s, 700), (255, 255, 255, 255))
        _ctext(d, w * s / 2, cy + 280 * s - 120 * s + 10 * s, f"{n}/36 GUNAS" + ("  ·  GOOD MATCH" if good else ""), F(PS, 28 * s), MAROON + (255,))
        return _shadow(_done(im, s), .25)
    if style == 4:      # rubber stamp
        w, h = 860, 380; im, s = _layer(w, h); d = ImageDraw.Draw(im)
        _ctext(d, w * s / 2, 0, "Arjun  ×  Aarti", F(CG, 76 * s, 650), DARK + (255,))
        sw, sh = 520, 210; st, s2 = _layer(sw, sh); ds = ImageDraw.Draw(st); col = (170, 30, 60, 255)
        ds.rounded_rectangle((6 * s2, 6 * s2, (sw - 6) * s2, (sh - 6) * s2), 18 * s2, outline=col, width=7 * s2)
        ds.rounded_rectangle((20 * s2, 20 * s2, (sw - 20) * s2, (sh - 20) * s2), 10 * s2, outline=col, width=2 * s2)
        _ctext(ds, sw * s2 / 2, 22 * s2, f"{n}/36", F(CG, 104 * s2, 700), col)
        _ctext(ds, sw * s2 / 2, 142 * s2, "GOOD MATCH" if good else "GUNA MILAN", F(PS, 36 * s2), col)
        st = st.rotate(-7, resample=Image.BICUBIC, expand=True)
        a = np.asarray(st).copy(); rng = np.random.default_rng(3)
        grain = cv2.GaussianBlur(rng.random(a.shape[:2]).astype(np.float32), (0, 0), 2.2); grain = (grain - grain.min()) / (grain.max() - grain.min())
        a[..., 3] = (a[..., 3] * np.clip(.55 + grain * .9, 0, 1)).astype(np.uint8); st = Image.fromarray(a)
        im.alpha_composite(st, (int(w * s / 2 - st.size[0] / 2), int(112 * s)))
        return _done(im, s)
    if style == 5:      # jharokha arch flanked by names
        w, h = 900, 340; im, s = _layer(w, h); d = ImageDraw.Draw(im); cx = w * s / 2; aw, top, bot = 130 * s, 14 * s, 300 * s
        def arch(off, fill=None, outline=None, wd=0):
            x0, x1 = cx - aw + off, cx + aw - off; yb = top + 120 * s
            pts = [(x0, bot - off)] + [(x0 + (x1 - x0) / 2 * (1 - math.cos(math.pi * k / 40)) , yb - (yb - top - off) * math.sin(math.pi * k / 40) ** 1.4) for k in range(41)] + [(x1, bot - off)]
            d.polygon(pts, fill=fill, outline=outline, width=wd)
        arch(0, fill=GOLD + (255,)); arch(6 * s, fill=(255, 249, 238, 255)); arch(16 * s, outline=GOLD + (170,), wd=2 * s)
        _ctext(d, cx, 78 * s, f"{n}", F(CG, 130 * s, 700), MAROON + (255,))
        _ctext(d, cx, 220 * s, "of 36 gunas", F(CG, 36 * s, 600), BROWN + (255,))
        for sx, nm, rs in ((-1, "Arjun", "Mithun"), (1, "Aarti", "Simha")):
            x = cx + sx * 285 * s
            _ctext(d, x, 100 * s, nm, F(CG, 74 * s, 650), MAROON + (255,))
            _ctext(d, x, 196 * s, rs.upper(), F(PS, 20 * s), BROWN + (255,))
            d.line((x - 70 * s, 186 * s, x + 70 * s, 186 * s), fill=GOLD + (200,), width=2 * s)
        if good:
            f = F(PS, 24 * s); tw = f.getlength("GOOD MATCH") + 50 * s
            d.rounded_rectangle((cx - tw / 2, 282 * s, cx + tw / 2, 330 * s), 24 * s, fill=MAROON + (255,), outline=GOLD + (255,), width=2 * s)
            _ctext(d, cx, 291 * s, "GOOD MATCH", f, CREAM + (255,))
        return _shadow(_done(im, s), .3)
    if style == 6:      # star line on a maroon card
        w, h = 900, 300; im, s = _layer(w, h); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), 40 * s, fill=(110, 16, 46, 250), outline=GOLD + (255,), width=3 * s)
        _ctext(d, w * s / 2, 14 * s, f"{n}/36", F(CG, 96 * s, 700), GOLD2 + (255,))
        x0, x1, yb = 150 * s, (w - 150) * s, 182 * s
        for k in range(36):
            u = k / 35; x = x0 + (x1 - x0) * u; y = yb - 34 * s * math.sin(math.pi * u)
            on = k < n; star4(d, x, y, (10 if on else 7) * s, (GOLD2 + (255,)) if on else (255, 230, 220, 70))
        for x, nm in ((92 * s, "Arjun"), ((w - 92) * s, "Aarti")):
            d.ellipse((x - 34 * s, yb - 34 * s, x + 34 * s, yb + 34 * s), fill=CREAM + (255,), outline=GOLD + (255,), width=3 * s)
            _ctext(d, x, yb - 32 * s, nm[0], F(CG, 50 * s, 700), MAROON + (255,))
            _ctext(d, x, yb + 42 * s, nm, F(PS, 22 * s), CREAM + (255,))
        _ctext(d, w * s / 2, 236 * s, "GUNAS MATCHED  ·  GOOD MATCH" if good else "GUNAS MATCHED", F(PS, 24 * s), CREAM + (255,))
        return _shadow(_done(im, s), .35)
    raise ValueError(style)
