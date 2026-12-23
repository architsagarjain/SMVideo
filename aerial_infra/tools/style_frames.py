"""Three 4:5 (1080x1350) style frames for the Aerial Infra 2026 year in review."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1350
PR = "assets/projects/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"InterDisplay-{w}.otf", s)
MONO = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)

def cover(path, w=W, h=H, fx=0.5, fy=0.5, zoom=1.0):
    im = Image.open(path).convert("RGB"); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

def extruded(text, f, face, side, depth=26, angle=(0.55, 1.0), pad=80, face2=None):
    """Solid 3D extruded type: stacked side layers, lit face with a vertical gradient, soft contact shadow."""
    x0, y0, x1, y1 = f.getbbox(text)
    w, h = x1 - x0 + 2 * pad + depth, y1 - y0 + 2 * pad + depth
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((pad - x0, pad - y0), text, font=f, fill=255)
    M = np.asarray(m).astype(np.float32) / 255
    out = np.zeros((h, w, 4), np.float32)
    # shadow
    sh = cv2.GaussianBlur(np.roll(np.roll(M, int(depth * 1.6), 0), int(depth * 0.9), 1), (0, 0), depth * 0.8)
    out[..., 3] = sh * 0.45
    side = np.array(side, np.float32); face = np.array(face, np.float32)
    for k in range(depth, 0, -1):
        L = np.roll(np.roll(M, int(k * angle[1]), 0), int(k * angle[0]), 1)
        shade = side * (0.62 + 0.38 * (1 - k / depth))
        a = L[..., None]
        out[..., :3] = out[..., :3] * (1 - a) + shade * a
        out[..., 3:] = np.maximum(out[..., 3:], a)
    yy = np.linspace(0, 1, h)[:, None, None]
    top = face * (1.08 - 0.16 * yy) if face2 is None else face * (1 - yy) + np.array(face2, np.float32) * yy
    a = M[..., None]
    out[..., :3] = out[..., :3] * (1 - a) + np.clip(top, 0, 255) * a
    out[..., 3:] = np.maximum(out[..., 3:], a)
    # bevel highlight on the upper-left edge of the face
    e = np.clip(M - np.roll(np.roll(M, 3, 0), 3, 1), 0, 1)[..., None]
    out[..., :3] = out[..., :3] * (1 - e * .5) + 255 * e * .5
    out[..., 3] *= 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")

def mask_for(path, w=W, h=H, fx=0.5, fy=0.5, zoom=1.0):
    import os
    m = "assets/masks/" + os.path.splitext(os.path.basename(path))[0] + ".png"
    return cover(m, w, h, fx, fy, zoom).convert("L")

def front(img, path, **kw):
    """Paste the cut-out subject back on top, so type can sit behind the machine."""
    ph = cover(path, **kw); m = mask_for(path, **kw)
    m = m.point(lambda v: 255 if v > 140 else int(v * 1.6))
    img.paste(ph.convert("RGBA"), (0, 0), m)
    return img

def grade(a, lift=0, gain=1.0, sat=1.0, warm=0):
    g = a.mean(2, keepdims=True); a = g + (a - g) * sat
    a = a * gain + lift; a[..., 0] += warm; a[..., 2] -= warm
    return a

# ---------- A: Blueprint to reality ----------
def frame_a():
    NAVY = np.array([12, 36, 72], np.float32); CY = (126, 214, 255)
    ph = cover(PR + "top/1QkGCx3ZiJqfZTLOGdgpQ4uGTQGSGTC1Q.jpg", fy=0.45); a = grade(np.asarray(ph).astype(np.float32), sat=1.1, gain=1.04)
    g = cv2.bilateralFilter(cv2.cvtColor(np.asarray(ph), cv2.COLOR_RGB2GRAY), 9, 60, 9)
    e = cv2.Canny(g, 50, 130).astype(np.float32) / 255
    e = np.maximum(e, cv2.GaussianBlur(e, (0, 0), 1.6) * 1.6).clip(0, 1)[..., None]
    yy, xx = np.mgrid[0:H, 0:W]
    grid = ((xx % 45 == 0) | (yy % 45 == 0)) * .08 + ((xx % 225 == 0) | (yy % 225 == 0)) * .14
    bp = NAVY * (1 - grid[..., None]) + np.array(CY) * grid[..., None]
    bp = bp * (1 - e) + np.array(CY) * e
    t = xx * 0.62 + (H - yy) * 0.38
    edge_pos = 560
    soft = np.clip((t - edge_pos) / 6, 0, 1)[..., None]
    out = bp * (1 - soft) + a * soft
    glow = np.exp(-((t - edge_pos) ** 2) / 90)[..., None]
    out = out + np.array([200, 235, 255]) * glow * 0.9
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(img)
    num = extruded("2,500+", font("Black", 176), (255, 255, 255), (60, 140, 200), depth=22)
    img.alpha_composite(num, (-20, 250))
    d.text((70, 560), "HOURS ON SITE", font=MONO(34), fill=CY)
    x0, x1, y = 70, 520, 616
    d.line((x0, y, x1, y), fill=CY, width=3)
    for x in (x0, x1): d.line((x, y - 16, x, y + 16), fill=CY, width=3)
    d.text((70, 70), "AERIAL INFRA", font=MONO(30), fill=CY); d.text((70, 110), "2026 / REV.05", font=MONO(22), fill=CY)
    d.rectangle((50, 1230, 1030, 1300), outline=CY, width=2)
    d.text((70, 1252), "DWG  YEAR-IN-REVIEW", font=MONO(22), fill=CY); d.text((760, 1252), "SCALE 1:2026", font=MONO(22), fill=CY)
    return img.convert("RGB")

# ---------- B: The climb, extruded type ----------
def frame_b():
    ph = cover(PR + "top/1CwUSMTjwpQ-RKJMr4OsKG0dNKQ2Xc_5o.jpg", fy=0.2, zoom=1.05)
    a = grade(np.asarray(ph).astype(np.float32), sat=1.15, gain=1.03, warm=4)
    yy = np.linspace(0, 1, H)[:, None, None]
    a = a * (1 - 0.35 * np.clip((yy - .6) / .4, 0, 1))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    ORANGE = (255, 122, 26); DEEP = (168, 62, 6)
    num = extruded("200", font("Black", 330), ORANGE, DEEP, depth=34, face2=(255, 150, 60))
    img.alpha_composite(num, (W // 2 - num.width // 2 + 10, 180))
    sub = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    m = mask_for(PR + "top/1CwUSMTjwpQ-RKJMr4OsKG0dNKQ2Xc_5o.jpg", fy=0.2, zoom=1.05).point(lambda v: 255 if v > 140 else int(v * 1.6))
    img.paste(sub, (0, 0), m)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # altimeter ruler down the right edge
    X = 1010
    for k in range(0, H, 18):
        big = (k // 18) % 5 == 0
        d.line((X - (34 if big else 14), k, X, k), fill=(255, 255, 255, 200 if big else 110), width=2)
    d.polygon([(X - 40, 640), (X - 70, 624), (X - 70, 656)], fill=ORANGE + (255,))
    tag = "ACCIDENT-FREE DAYS"
    f = font("Bold", 38); tw = f.getlength(tag)
    d.rounded_rectangle((W // 2 - tw / 2 - 28, 690, W // 2 + tw / 2 + 28, 752), 31, fill=(16, 22, 34, 215))
    d.text((W // 2, 721), tag, font=f, fill=(255, 255, 255, 255), anchor="mm")
    d.text((60, 60), "AERIAL INFRA", font=font("Bold", 30), fill=(255, 255, 255, 255))
    d.text((60, 98), "2026 · going up", font=font("Medium", 24), fill=(255, 255, 255, 210))
    return Image.alpha_composite(img, ov).convert("RGB")

# ---------- C: Neon truss (night) ----------
def frame_c():
    ph = cover(PR + "top/15eqVbi4IpnLGW9If79hsG1P7CZiDO2Ed.jpg", fy=0.35)
    a = np.asarray(ph).astype(np.float32)
    g = cv2.cvtColor(np.asarray(ph), cv2.COLOR_RGB2GRAY)
    e = cv2.Canny(cv2.GaussianBlur(g, (3, 3), 0), 70, 160).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    e *= (yy < H * 0.62) * (np.random.default_rng(3).random(e.shape) < 0.55)                       # trace only the roof truss
    reveal = np.clip((xx * 0.4 + yy * 0.2 - 120) / 40, 0, 1)   # part-drawn, as if the light is still travelling
    e = e * (1 - reveal * 0.0)
    core = cv2.GaussianBlur(e, (0, 0), 0.7) * 1.3
    halo = cv2.GaussianBlur(e, (0, 0), 5) * 3 + cv2.GaussianBlur(e, (0, 0), 16) * 5
    base = grade(a, gain=0.42, sat=0.6) + np.array([0, 6, 18])
    NEON = np.array([255, 170, 60], np.float32)
    out = base + NEON * halo.clip(0, 1.2)[..., None] * 0.55 + np.array([255, 240, 210]) * core.clip(0, 1)[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
    num = extruded("7", font("Black", 560), (255, 196, 110), (150, 70, 10), depth=30, face2=(255, 140, 40))
    gl = num.filter(ImageFilter.GaussianBlur(30)); gla = np.asarray(gl).copy(); gla[..., 3] = (gla[..., 3] * 0.6).astype(np.uint8)
    img.alpha_composite(Image.fromarray(gla), (520, 520)); img.alpha_composite(num, (520, 520))
    sub = Image.fromarray(np.clip(grade(a, gain=0.85, sat=0.8), 0, 255).astype(np.uint8)).convert("RGBA")
    m = mask_for(PR + "top/15eqVbi4IpnLGW9If79hsG1P7CZiDO2Ed.jpg", fy=0.35).point(lambda v: 255 if v > 140 else int(v * 1.6))
    img.paste(sub, (0, 0), m)
    d = ImageDraw.Draw(img)
    d.text((80, 1040), "SITES.", font=font("Black", 96), fill=(255, 255, 255))
    d.text((84, 1150), "ONE STANDARD: SAFETY & PRECISION", font=font("Bold", 26), fill=(255, 196, 120))
    d.text((60, 60), "AERIAL INFRA", font=font("Bold", 30), fill=(255, 255, 255))
    d.text((60, 98), "2026 after dark", font=font("Medium", 24), fill=(255, 196, 120))
    return img.convert("RGB")

out = sys.argv[1]
fr = [frame_a(), frame_b(), frame_c()]
for k, f in zip("ABC", fr): f.save(f"{out}/style_{k}.jpg", quality=93)
board = Image.new("RGB", (3 * 540 + 4 * 24, 675 + 48), (22, 22, 22))
for k, f in enumerate(fr): board.paste(f.resize((540, 675), Image.LANCZOS), (24 + k * 564, 24))
board.save(f"{out}/style_board.jpg", quality=92)
