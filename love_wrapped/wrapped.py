"""Shaadi Mangalam 'Love Wrapped' reel (Spotify-Wrapped style), drawn in code: 8 story slides, under 40 s.
Usage: python3 wrapped.py OUT.mp4 START END   |   python3 wrapped.py - --stills t1,t2 DIR"""
import sys, os, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "..", "fonts")
W, H, FPS = 1080, 1920, 30
F = {k: os.path.join(FD, v) for k, v in dict(xb="Poppins-ExtraBold.ttf", b="Poppins-Bold.ttf", bi="Poppins-BoldItalic.ttf", sbi="Poppins-SemiBoldItalic.ttf",
                                              mi="Poppins-MediumItalic.ttf", sb="Poppins-SemiBold.ttf", pf="PlayfairDisplay-Var.ttf").items()}
CREAM = (255, 244, 234); GOLD = (242, 184, 92); ROSE = (229, 84, 118); MAROON = (112, 18, 48); BLUSH = (247, 178, 168)
ORIG = [0.0, 5.3, 12.4, 18.3, 25.9, 33.8, 39.8, 46.6, 51.45]          # slide starts the animations were authored on (reference timing)
NEW = [0.0, 4.4, 9.7, 14.3, 19.8, 25.4, 30.0, 35.1, 39.8]             # tightened to stay under 40 s; each slide's animation is time-scaled to fit
SLIDES = NEW[:-1]; FOOT = NEW[-1]; TOTAL = FOOT
def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x, c=1.7): x = clamp(x); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
_fc = {}
def font(k, s):
    if (k, s) not in _fc:
        f = ImageFont.truetype(F[k], s)
        if k == "pf": f.set_variation_by_axes([800])
        _fc[(k, s)] = f
    return _fc[(k, s)]
def grad(h, w, c1=ROSE, c2=GOLD, diag=True):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = ((xx / max(w, 1)) * .6 + (yy / max(h, 1)) * .4) if diag else yy / max(h, 1)
    return np.array(c1, np.float32) * (1 - t[..., None]) + np.array(c2, np.float32) * t[..., None]
# ---------------- layers (RGBA float, premultiplied-free) ----------------
def text(lines, fk, size, color=CREAM, gradient=False, spacing=1.12, align="c", runs=None):
    """Multi-line text. `runs` lets one line mix colours: {line_index: [(text, colour), ...]}."""
    if isinstance(lines, str): lines = lines.split("\n")
    f = font(fk, size); d0 = ImageDraw.Draw(Image.new("L", (4, 4))); asc, desc = f.getmetrics(); lh = int(size * spacing)
    ws = [d0.textlength(l, font=f) for l in lines]; Wd = int(max(ws)) + 40; Hd = lh * (len(lines) - 1) + asc + desc + 30
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = 20 + (Wd - 40 - ws[i]) / 2 if align == "c" else 20
        if runs and i in runs:
            for seg, col in runs[i]: d.text((x, 12 + i * lh), seg, font=f, fill=col + (255,)); x += d.textlength(seg, font=f)
        else: d.text((x, 12 + i * lh), l, font=f, fill=color + (255,))
    L = np.asarray(im, np.float32) / 255
    if gradient: L[..., :3] = grad(Hd, Wd) / 255
    return L
def pill(w, h, fill=None, outline=None, r=None, width=4, gradfill=False):
    r = r or h // 2; S = 3; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([width * S, width * S, (w - width) * S, (h - width) * S], r * S, fill=(255, 255, 255, 255) if (fill or gradfill) else None,
                        outline=(255, 255, 255, 255) if outline else None, width=width * S)
    m = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32)[..., 3] / 255
    col = grad(h, w) if (gradfill or outline == "grad") else np.zeros((h, w, 3), np.float32) + np.array(fill or outline, np.float32)
    return np.dstack([col / 255, m])
def stack(base, top, x, y):
    """Composite RGBA layer `top` onto RGBA `base` at (x, y) (top-left)."""
    h, w = top.shape[:2]; reg = base[y:y + h, x:x + w]; a = top[..., 3:4]
    reg[..., :3] = reg[..., :3] * (1 - a) + top[..., :3] * a; reg[..., 3:4] = reg[..., 3:4] + a * (1 - reg[..., 3:4]); return base
def canvas(w, h): return np.zeros((h, w, 4), np.float32)
def icon(kind, s=64, col=CREAM, width=5):
    S = 4; im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = col + (255,); lw = width * S; z = s * S
    if kind == "note":
        d.line([(z * .38, z * .72), (z * .38, z * .18), (z * .82, z * .10), (z * .82, z * .62)], fill=c, width=lw, joint="curve")
        for cx, cy in ((z * .28, z * .74), (z * .72, z * .64)): d.ellipse([cx - z * .12, cy - z * .1, cx + z * .12, cy + z * .1], outline=c, width=lw)
    elif kind == "heart":
        t = np.linspace(0, 2 * np.pi, 120); pts = [(z / 2 + z * .027 * 16 * math.sin(a) ** 3, z * .47 - z * .027 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in t]
        d.line(pts + [pts[0]], fill=c, width=lw, joint="curve")
    elif kind == "heartfill":
        t = np.linspace(0, 2 * np.pi, 120); pts = [(z / 2 + z * .029 * 16 * math.sin(a) ** 3, z * .47 - z * .029 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in t]
        d.polygon(pts, fill=c)
    elif kind == "bookmark": d.line([(z * .25, z * .1), (z * .75, z * .1), (z * .75, z * .9), (z * .5, z * .68), (z * .25, z * .9), (z * .25, z * .1)], fill=c, width=lw, joint="curve")
    elif kind == "house": d.line([(z * .12, z * .5), (z * .5, z * .14), (z * .88, z * .5)], fill=c, width=lw, joint="curve"); d.line([(z * .22, z * .42), (z * .22, z * .88), (z * .78, z * .88), (z * .78, z * .42)], fill=c, width=lw, joint="curve"); d.rectangle([z * .42, z * .62, z * .58, z * .88], outline=c, width=lw)
    elif kind == "sparkle":
        pts = []
        for k in range(8): a = k * math.pi / 4; rr = z * .44 if k % 2 == 0 else z * .12; pts.append((z / 2 + rr * math.sin(a), z / 2 - rr * math.cos(a)))
        d.line(pts + [pts[0]], fill=c, width=lw, joint="curve")
    elif kind == "hanger": d.line([(z * .5, z * .32), (z * .5, z * .22)], fill=c, width=lw); d.arc([z * .4, z * .05, z * .6, z * .25], 180, 360 + 60, fill=c, width=lw); d.line([(z * .5, z * .32), (z * .06, z * .78), (z * .94, z * .78), (z * .5, z * .32)], fill=c, width=lw, joint="curve")
    elif kind == "calendar": d.rounded_rectangle([z * .1, z * .18, z * .9, z * .9], z * .08, outline=c, width=lw); d.line([(z * .1, z * .38), (z * .9, z * .38)], fill=c, width=lw); [d.line([(x, z * .06), (x, z * .26)], fill=c, width=lw) for x in (z * .32, z * .68)]
    elif kind == "check": d.ellipse([z * .06, z * .06, z * .94, z * .94], outline=c, width=lw); d.line([(z * .3, z * .52), (z * .45, z * .67), (z * .72, z * .36)], fill=c, width=lw, joint="curve")
    elif kind == "play": d.polygon([(z * .25, z * .12), (z * .25, z * .88), (z * .88, z * .5)], fill=c)
    elif kind == "person": d.ellipse([z * .05, z * .05, z * .95, z * .95], outline=c, width=lw); d.ellipse([z * .36, z * .22, z * .64, z * .5], outline=c, width=lw); d.arc([z * .2, z * .52, z * .8, z * 1.05], 200, 340, fill=c, width=lw)
    return np.asarray(im.resize((s, s), Image.LANCZOS), np.float32) / 255
def logo_badge():
    """Cream lotus mark (traced from the SM logo, re-thresholded for crisp edges) over a tracked serif wordmark."""
    m = cv2.imread(os.path.join(HERE, "lotus_mask.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    m = cv2.resize(m, (int(m.shape[1] * 96 / m.shape[0]), 96), interpolation=cv2.INTER_AREA)
    f1, f2 = font("pf", 44), font("sb", 19); d0 = ImageDraw.Draw(Image.new("L", (4, 4)))
    def tracked(txt, f, tr):
        ws = [d0.textlength(c, font=f) for c in txt]; w = int(sum(ws) + tr * (len(txt) - 1)) + 8; asc, desc = f.getmetrics()
        im = Image.new("L", (w, asc + desc + 6), 0); d = ImageDraw.Draw(im); x = 4
        for c, cw in zip(txt, ws): d.text((x, 2), c, font=f, fill=255); x += cw + tr
        return np.asarray(im, np.float32) / 255
    t1, t2 = tracked("SHAADI", f1, 9), tracked("MANGALAM", f2, 7)
    Wd = max(m.shape[1], t1.shape[1], t2.shape[1]) + 10; Hd = m.shape[0] + t1.shape[0] + t2.shape[0] + 6; A = np.zeros((Hd, Wd), np.float32); y = 0
    for part in (m, t1, t2):
        x = (Wd - part.shape[1]) // 2; A[y:y + part.shape[0], x:x + part.shape[1]] = np.maximum(A[y:y + part.shape[0], x:x + part.shape[1]], part); y += part.shape[0] + (2 if part is m else 0)
    col = np.zeros((Hd, Wd, 3), np.float32) + np.array(CREAM, np.float32) / 255
    return np.dstack([col, A])
BADGE = logo_badge()
# ---------------- background ----------------
rng = np.random.default_rng(3); BW, BH = 135, 240
BLOBS = [(rng.uniform(0, 1), rng.choice([0, 1]), rng.uniform(.05, .11), rng.uniform(.18, .32), rng.uniform(-.05, .05), [MAROON, ROSE, GOLD, (190, 40, 80), BLUSH][k % 5], rng.uniform(0, 6.28)) for k in range(16)]
yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32) / np.float32([BH, BW]).reshape(2, 1, 1)
GRAIN = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .8) for _ in range(6)]
def background(t, n):
    img = np.zeros((BH, BW, 3), np.float32) + np.array([28, 6, 14], np.float32)
    for x0, side, ry, rx, v, col, ph in BLOBS:
        cx = (x0 + v * t + .06 * math.sin(.6 * t + ph)) % 1.3 - .15; cy = (0.0 if side == 0 else 1.0) + (.03 if side == 0 else -.03) * math.sin(.8 * t + ph)
        g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)); img += g[..., None] * (np.array(col, np.float32) - img) * .85
    img = cv2.resize(cv2.GaussianBlur(img, (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip(img + GRAIN[n % 6][..., None] * 3.5, 0, 255)
# ---------------- compositing ----------------
def put(img, L, cx, cy, a=1.0, s=1.0, ang=0.0, blur=0.0, wipe=None):
    if a <= .003 or s <= .01: return img
    if wipe is not None:                                                    # left-to-right reveal (typing feel)
        w = L.shape[1]; edge = wipe * (w + 60) - 60; L = L.copy(); L[..., 3] *= np.clip((edge - np.arange(w)) / 60, 0, 1)[None, :]
    if blur > .4: L = cv2.GaussianBlur(L, (0, 0), blur)
    h, w = L.shape[:2]; R = int(math.hypot(w, h) * s / 2) + 4; x0, y0 = int(cx) - R, int(cy) - R
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, s); M[0, 2] += R - w / 2 + (cx - int(cx)); M[1, 2] += R - h / 2 + (cy - int(cy))
    Lw = cv2.warpAffine(L, M, (2 * R, 2 * R), flags=cv2.INTER_LINEAR)
    xs, ys, xe, ye = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    if xe <= xs or ye <= ys: return img
    sub = Lw[ys - y0:ye - y0, xs - x0:xe - x0]; al = sub[..., 3:4] * a
    img[ys:ye, xs:xe] = img[ys:ye, xs:xe] * (1 - al) + sub[..., :3] * 255 * al; return img
def glow(img, cx, cy, r, col, a):
    x0, y0, x1, y1 = int(max(0, cx - 2 * r)), int(max(0, cy - 2 * r)), int(min(W, cx + 2 * r)), int(min(H, cy + 2 * r))
    yy_, xx_ = np.mgrid[y0:y1, x0:x1].astype(np.float32); g = np.exp(-((xx_ - cx) ** 2 + (yy_ - cy) ** 2) / (2 * (r * .7) ** 2)) * a
    img[y0:y1, x0:x1] += (np.array(col, np.float32) - img[y0:y1, x0:x1]) * g[..., None] * .8; return img
def rise(img, L, cx, cy, t, t0, d=.5):
    p = (t - t0) / d
    if p <= 0: return img
    return put(img, L, cx, cy + (1 - eo(p)) * 34, smooth(p), blur=(1 - eo(p)) * 6)
def pop(img, L, cx, cy, t, t0, ang=0.0, d=.45):
    p = (t - t0) / d
    if p <= 0: return img
    return put(img, L, cx, cy, smooth(p * 1.6), .55 + .45 * back(p), ang * eo(p))
def words(img, text_, fk, size, cx, cy, t, t0, per=.07, color=CREAM, maxw=860):
    """Word-by-word rise for a paragraph (wrapped, centred)."""
    f = font(fk, size); d0 = ImageDraw.Draw(Image.new("L", (4, 4))); sp = d0.textlength(" ", font=f); lines = [[]]; wcur = 0
    for wd in text_.split(" "):
        ww = d0.textlength(wd, font=f)
        if wcur + ww > maxw and lines[-1]: lines.append([]); wcur = 0
        lines[-1].append((wd, ww)); wcur += ww + sp
    lh = size * 1.18; k = 0; y = cy - lh * (len(lines) - 1) / 2
    for ln in lines:
        tw = sum(w for _, w in ln) + sp * (len(ln) - 1); x = cx - tw / 2
        for wd, ww in ln:
            img = rise(img, cached_text(wd, fk, size, color), x + ww / 2, y, t, t0 + k * per, .4); x += ww + sp; k += 1
        y += lh
    return img
_tc = {}
def cached_text(s, fk, size, color=CREAM, gradient=False):
    k = (s, fk, size, color, gradient)
    if k not in _tc: _tc[k] = text(s, fk, size, color, gradient)
    return _tc[k]
def stroke_draw(img, pts, p, cols=(ROSE, GOLD), width=7):
    """Draw the first fraction p of a polyline with a rose->gold gradient stroke."""
    n = max(2, int(len(pts) * clamp(p)))
    if p <= 0: return img
    lay = np.zeros((H, W), np.uint8); cv2.polylines(lay, [np.round(np.array(pts[:n]) * 8).astype(np.int32)], False, 255, width, cv2.LINE_AA, shift=3)
    ys, xs = np.nonzero(lay)
    if not len(ys): return img
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; m = lay[y0:y1, x0:x1].astype(np.float32)[..., None] / 255
    g = grad(y1 - y0, x1 - x0, cols[0], cols[1]); img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + g * m; return img
# ---------------- slide content ----------------
def heart_path(cx, cy, s):
    t = np.linspace(-math.pi, math.pi, 90); return [(cx + s * 16 * math.sin(a) ** 3, cy - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in t]
SQUIG = [(x, 1170 + 26 * math.sin((x - 140) / 70) * math.exp(-((x - 450) / 380) ** 2)) for x in np.linspace(130, 690, 60)] + heart_path(790, 1150, 4.6)[45:] + heart_path(790, 1150, 4.6)[:45] + [(870, 1205), (960, 1250)]
LETTERS = {}
def letter_layers(word, fk, size):
    if word not in LETTERS:
        f = font(fk, size); d0 = ImageDraw.Draw(Image.new("L", (4, 4))); tw = d0.textlength(word, font=f); x = -tw / 2; out = []
        for c in word:
            cw = d0.textlength(c, font=f); out.append((text(c, fk, size, gradient=True), x + cw / 2)); x += cw
        LETTERS[word] = out
    return LETTERS[word]
def sparks(img, cx, cy, t, t0, rot=0):
    p = eo((t - t0) / .35)
    for k, a in enumerate((-.9, -.45, 0)):
        a += rot; r0, r1 = 18, 18 + 46 * p; ca, sa = math.cos(a - 1.57), math.sin(a - 1.57)
        if p > 0: img = stroke_draw(img, [(cx + ca * r0, cy + sa * r0), (cx + ca * r1, cy + sa * r1)], 1.0, (CREAM, CREAM), 5)
    return img
def slide(i, img, t):
    """t: seconds since this slide started."""
    if i == 0:
        img = rise(img, cached_text("Your 2026", "bi", 84), 540, 560, t, .15)
        img = sparks(img, 300, 530, t, .9)
        for wd, size, y, t0 in (("Love", 230, 745, .25), ("Wrapped", 170, 925, .45)):
            for k, (L, dx) in enumerate(letter_layers(wd, "xb", size)):
                p = (t - t0 - k * .05) / .55; r = np.random.default_rng(k * 7 + size)
                if p <= 0: continue
                e = eo(p); img = put(img, L, 540 + dx + (1 - e) * r.uniform(-260, 260), y + (1 - e) * r.uniform(-300, 200), smooth(p * 1.5), .6 + .4 * back(p), (1 - e) * r.uniform(-60, 60))
        img = rise(img, cached_text("is here.", "b", 96), 540, 1060, t, 1.25)
        img = stroke_draw(img, SQUIG, smooth((t - 1.6) / 1.0), width=8)
        img = words(img, "Dedicated to the person you haven't met yet.", "sbi", 64, 540, 1420, t, 2.6, maxw=760)
    elif i == 1:
        img = rise(img, cached_text("You're in the top", "mi", 66), 540, 560, t, .25)
        p = (t - 1.1) / .5
        if p > 0:
            v = min(.01, .01 * eo((t - 1.1) / .9)); s = f"{v:.2f}%"
            img = put(img, cached_text(s, "xb", 260, gradient=True), 540, 770, smooth(p * 1.6), .7 + .3 * back(p))
        img = rise(img, cached_text("of listeners of", "mi", 62), 540, 945, t, 2.2)
        p = (t - 3.0) / .5
        if p > 0:
            box = pill(600, 250, outline="grad", r=60, width=5); box = stack(box, text("“This is going to be\nour song someday.”", "mi", 52), 300 - 290, 26)
            pulse = 1 + .08 * math.sin(max(0, t - 3.6) * 6)
            img = put(img, box, 540, 1130, smooth(p * 1.6), .7 + .3 * back(p)); img = put(img, icon("play", 54), 540, 1206, smooth(p * 1.6), pulse)
        img = words(img, "Your love story hasn't started yet, but the soundtrack is ready.", "mi", 58, 540, 1420, t, 4.2, maxw=900)
    elif i == 2:
        img = sparks(img, 205, 500, t, .4); img = put(img, cached_text("Your Top 5 Tracks", "bi", 84), 560, 540, 1, wipe=eo((t - .2) / .9))
        rows = [("note", "Adding this to my\nwedding playlist."), ("heart", "Okay, I need a\npartner like this."), ("bookmark", "Saving this for\nwhen I get married."),
                ("house", "Imagine having someone\nto come home to."), ("sparkle", "God, I've seen what\nyou've done for others.")]
        for k, (ic, tx) in enumerate(rows):
            p = (t - 1.1 - k * .75) / .5
            if p <= 0: continue
            y = 735 + k * 165; row = pill(760, 132, outline="grad", r=66, width=4)
            num = pill(132, 132, gradfill=True); num = stack(num, text(f"0{k + 1}", "b", 56), 66 - text(f"0{k + 1}", "b", 56).shape[1] // 2, 66 - text(f"0{k + 1}", "b", 56).shape[0] // 2 - 4)
            row = stack(row, num, 0, 0); row = stack(row, icon(ic, 62), 160, 35); T = text(tx, "mi", 40, spacing=1.15); row = stack(row, T, 470 - T.shape[1] // 2, 66 - T.shape[0] // 2)
            img = glow(img, 540 - 314, y, 70, ROSE, .35 * smooth(p))
            img = put(img, row, 540 + (1 - eo(p)) * -500, y, smooth(p * 1.4), blur=(1 - eo(p)) * 8)
    elif i == 3:
        img = rise(img, cached_text("You saved", "bi", 84), 540, 470, t, .2)
        p = (t - .8) / .4
        if p > 0: img = put(img, cached_text(str(int(round(786 * eo((t - .8) / 1.3)))), "xb", 330, gradient=True), 540, 690, smooth(p * 1.6), .8 + .2 * back(p))
        img = rise(img, cached_text("couple reels.", "sbi", 80), 540, 895, t, 2.1)
        p = (t - 2.8) / .45
        if p > 0:
            ic = pill(190, 190, gradfill=True, r=48); ic = stack(ic, icon("play", 90, CREAM), 58, 52)
            for x in (38, 80, 122): ic = stack(ic, np.dstack([np.zeros((10, 26, 3), np.float32) + np.array(CREAM, np.float32) / 255, np.ones((10, 26, 1), np.float32)]), x, 28)
            img = put(img, ic, 540, 1080, smooth(p * 1.5), .5 + .5 * back(p), 6 * (1 - eo(p)))
        img = words(img, "From matching outfits to Sunday breakfast dates.", "mi", 56, 540, 1300, t, 3.5, maxw=800)
        p = (t - 4.8) / .45
        if p > 0:
            T = text("Your future partner has\nquite a few reels to catch up on.", "sbi", 46, MAROON); B = pill(T.shape[1] + 50, T.shape[0] + 26, gradfill=True, r=44)
            B = stack(B, T, 25, 13); img = put(img, B, 540, 1500, smooth(p * 1.6), .6 + .4 * back(p), -2 * eo(p))
    elif i == 4:
        img = rise(img, cached_text("Your Top Artist", "bi", 80), 540, 470, t, .2)
        p = (t - .7) / .5
        if p > 0:
            img = glow(img, 540, 720, 230 * (1 + .06 * math.sin(t * 3)), (220, 40, 70), .9 * smooth(p))
            av = pill(300, 300, gradfill=True); av = stack(av, icon("person", 210, CREAM, 6), 45, 45); av = stack(av, icon("heartfill", 86, BLUSH), 107, 175)
            img = put(img, av, 540, 720, smooth(p * 1.5), .5 + .5 * back(p))
        p = (t - 1.5) / .45
        if p > 0:
            T = text("Your Future\nPartner", "sbi", 58); B = pill(T.shape[1] + 40, T.shape[0] + 10, gradfill=True, r=22); B = stack(B, T, 20, 5)
            img = put(img, B, 540, 925, smooth(p * 1.6), .6 + .4 * back(p))
        img = rise(img, cached_text("You've dedicated", "pf", 80), 540, 1105, t, 2.5)
        p = (t - 3.0) / .45
        if p > 0:
            n = str(int(round(47 * eo((t - 3.0) / 1.0))))
            img = put(img, text(f"{n} songs to them.", "pf", 80, runs={0: [(n, GOLD), (" songs to them.", CREAM)]}), 540, 1205 + (1 - eo(p)) * 30, smooth(p))
        img = words(img, "And you don't even know their name yet.", "mi", 56, 540, 1400, t, 4.2, maxw=720)
        img = stroke_draw(img, [(x, 1505 - 14 * math.sin((x - 380) / 320 * math.pi)) for x in np.linspace(380, 700, 40)], smooth((t - 5.3) / .5), (GOLD, ROSE), 5)
    elif i == 5:
        img = rise(img, cached_text("Your 2026\nListening Club", "bi", 74), 540, 500, t, .2)
        p = (t - .8) / .5
        if p > 0:
            T = text("The\nCertified\nRomantic", "pf", 62, spacing=1.02, align="l"); B = pill(T.shape[1] + 190, T.shape[0] + 40, gradfill=True, r=46); B = stack(B, T, 24, 20)
            B = stack(B, icon("heart", 120, CREAM, 6), T.shape[1] + 40, (B.shape[0] - 120) // 2); img = put(img, B, 540, 800, smooth(p * 1.6), .5 + .5 * back(p), -3 * eo(p))
        for k, (tx, t0) in enumerate((("You want the big romantic moments.", 1.9), ("But also someone who saves you the last slice of pizza.", 3.1))):
            y = 1070 + k * 230; p = (t - t0) / .45
            if p > 0: img = put(img, icon("check", 74, CREAM, 5), 200, y, smooth(p * 1.6), .6 + .4 * back(p))
            img = words(img, tx, "mi", 54, 600, y, t, t0 + .2, maxw=640)
        p = (t - 4.4) / .4
        if p > 0:
            T = text("Especially the pizza.", "pf", 54); B = pill(T.shape[1] + 50, T.shape[0] + 16, gradfill=True, r=16); B = stack(B, T, 25, 8)
            img = put(img, B, 540, 1530, smooth(p * 1.6), .4 + .6 * back(p, 2.4), 4 * eo(p))
    elif i == 6:
        img = rise(img, cached_text("Your 2026", "bi", 78), 540, 470, t, .2)
        for k, (L, dx) in enumerate(letter_layers("LOVE STATS", "xb", 150)):
            p = (t - .5 - k * .05) / .4
            if p > 0: img = put(img, L, 540 + dx, 610 + (1 - eo(p)) * 60, smooth(p * 1.5), .7 + .3 * back(p))
        rows = [("hanger", "23 wedding outfits\nshortlisted."), ("note", "47 love songs\ndedicated."), ("calendar", "86 imaginary\nSunday dates."), ("sparkle", "One very specific\n11:11 wish.")]
        for k, (ic, tx) in enumerate(rows):
            p = (t - 1.4 - k * .85) / .5
            if p <= 0: continue
            y = 820 + k * 185; row = pill(720, 150, outline="grad", r=75, width=4); row = stack(row, icon(ic, 72), 60, 39); T = text(tx, "pf", 48, spacing=1.05)
            row = stack(row, T, 165, 75 - T.shape[0] // 2); img = put(img, row, 540, y, smooth(p * 1.4), .9 + .1 * eo(p), blur=(1 - eo(p)) * 10)
    elif i == 7:
        p = (t - .25) / .5
        if p > 0:
            img = put(img, icon("heartfill", 70, GOLD), 540, 480 - (1 - eo(p)) * 40, smooth(p * 1.4))
        for cx in (500, 580):
            img = stroke_draw(img, [(cx + 72 * math.cos(a), 600 + 72 * math.sin(a)) for a in np.linspace(-1.57, 4.71, 80)], smooth((t - .3) / .8), (GOLD, ROSE), 9)
        img = words(img, "You've made enough memories in your head.", "mi", 62, 540, 830, t, 1.0, maxw=800)
        p = (t - 2.1) / .5
        if p > 0: img = put(img, text("Let's make\nsome real ones\nin 2027.", "pf", 88, runs={0: [("Let's ", CREAM), ("make", GOLD)]}), 540, 1110 + (1 - eo(p)) * 34, smooth(p), blur=(1 - eo(p)) * 6)
        p = (t - 3.2) / .45
        if p > 0:
            T = text("on Shaadi Mangalam", "sbi", 50, MAROON); B = pill(T.shape[1] + 56, T.shape[0] + 20, gradfill=True); B = stack(B, T, 28, 10)
            img = put(img, B, 540, 1355, smooth(p * 1.6), .6 + .4 * back(p))
    return img
def progress(img, i, t):
    n = len(SLIDES); gap = 10; w = (W - 80 - gap * (n - 1)) / n
    for k in range(n):
        x0 = 40 + k * (w + gap); d = NEW[k + 1] - NEW[k]; f = 1.0 if k < i else (clamp(t / d) if k == i else 0.0)
        cv2.rectangle(img, (int(x0), 52), (int(x0 + w), 58), (110, 80, 90), -1, cv2.LINE_AA)
        if f > 0: cv2.rectangle(img, (int(x0), 52), (int(x0 + w * f), 58), CREAM, -1, cv2.LINE_AA)
    return img
def frame(n, endf):
    t = n / FPS
    i = max(k for k, s in enumerate(SLIDES) if t >= s - 1e-6); img = background(t, n)
    k = (ORIG[i + 1] - ORIG[i]) / (NEW[i + 1] - NEW[i]); ts = (t - SLIDES[i]) * k            # authored slide time
    end = NEW[i + 1]; out = clamp((t - (end - .25)) / .25) if i + 1 < len(SLIDES) else 0.0
    lay = slide(i, np.zeros((H, W, 3), np.float32) + img, ts)
    if out > 0:                                                            # quick zoom-blur exit into the next slide
        z = 1 + .06 * out; M = np.float32([[z, 0, 540 - 540 * z], [0, z, 960 - 960 * z]]); lay = cv2.GaussianBlur(cv2.warpAffine(lay, M, (W, H)), (0, 0), 1 + 10 * out)
        lay = lay * (1 - out) + img * out
    img = lay
    bp = smooth(t / .8); img = put(img, BADGE, 540, 185 + (1 - bp) * 10, bp)
    img = progress(img, i, t - SLIDES[i])
    if t > FOOT - .4: img = img * (1 - smooth((t - (FOOT - .4)) / .4))      # gentle fade to black at the very end
    return np.clip(img, 0, 255).astype(np.uint8)
def main():
    OUT = sys.argv[1]; a = sys.argv[2:]; endf = None
    if "--stills" in a:
        ts = [float(x) for x in a[a.index("--stills") + 1].split(",")]; d = a[a.index("--stills") + 2]; os.makedirs(d, exist_ok=True)
        for t in ts: Image.fromarray(frame(int(round(t * FPS)), endf)).save(os.path.join(d, f"t{t:06.2f}.jpg"), quality=88)
        return
    s, e = int(a[0]), int(a[1])
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for n in range(s, e): enc.stdin.write(frame(n, endf).tobytes())
    enc.stdin.close(); enc.wait()
if __name__ == "__main__": main()
