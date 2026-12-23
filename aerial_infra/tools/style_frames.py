"""Three style frames (1080x1920) for the Aerial Infra 2026 year-in-review, to pick a direction."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
P = "assets/photos/img{}.jpg"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"InterDisplay-{w}.otf", s)
MONO = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)

def cover(path, w=W, h=H, fx=0.5, fy=0.5):
    im = Image.open(path).convert("RGB"); s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

# ---------- A: Blueprint to reality ----------
def frame_a():
    NAVY = np.array([16, 42, 78], np.float32); CY = (120, 210, 255)
    ph = cover(P.format(8)); a = np.asarray(ph).astype(np.float32)
    g = cv2.GaussianBlur(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY), (5, 5), 0)
    e = cv2.Canny(g, 60, 140); e = cv2.dilate(e, np.ones((2, 2), np.uint8)).astype(np.float32)[..., None] / 255
    bp = np.ones_like(a) * NAVY
    yy, xx = np.mgrid[0:H, 0:W]
    grid = ((xx % 60 == 0) | (yy % 60 == 0)).astype(np.float32)[..., None] * 0.10
    grid += ((xx % 300 == 0) | (yy % 300 == 0)).astype(np.float32)[..., None] * 0.12
    bp = bp * (1 - grid) + np.array(CY) * grid
    bp = bp * (1 - e * .95) + np.array(CY) * e * .95
    wipe = (xx + (H - yy) * 0.35 > 1150).astype(np.float32)          # diagonal reveal edge
    soft = cv2.GaussianBlur(wipe, (0, 0), 3)[..., None]
    out = bp * (1 - soft) + a * soft
    edge = np.exp(-((xx + (H - yy) * 0.35 - 1150) ** 2) / 30).astype(np.float32)[..., None]
    out = out * (1 - edge) + np.array([255, 255, 255]) * edge
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    # dimension callout
    x0, x1, y = 90, 560, 560
    d.line((x0, y, x1, y), fill=CY, width=3)
    for x in (x0, x1): d.line((x, y - 22, x, y + 22), fill=CY, width=3)
    d.polygon([(x0, y), (x0 + 22, y - 9), (x0 + 22, y + 9)], fill=CY); d.polygon([(x1, y), (x1 - 22, y - 9), (x1 - 22, y + 9)], fill=CY)
    d.text((x0, y - 150), "2,500+", font=font("Bold", 120), fill=(255, 255, 255))
    d.text((x0 + 4, y + 26), "HOURS ON SITE · 2026", font=MONO(30), fill=CY)
    d.text((70, 90), "AERIAL INFRA", font=MONO(34), fill=CY); d.text((70, 136), "SHEET 03 / 08   REV 2026", font=MONO(24), fill=CY)
    d.rectangle((60, 1760, 1020, 1860), outline=CY, width=2)
    d.text((84, 1786), "DWG: YEAR-IN-REVIEW", font=MONO(26), fill=CY); d.text((640, 1786), "SCALE 1:2026", font=MONO(26), fill=CY)
    return img

# ---------- B: The climb (altimeter) ----------
def frame_b():
    ph = cover(P.format(1), fy=0.35); a = np.asarray(ph).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    shade = 0.25 + 0.75 * np.clip(1.2 - yy * 1.1, 0, 1) * 0 + 0.0
    xr = np.linspace(0, 1, W)[None, :, None]
    band = np.exp(-((yy - 0.56) ** 2) / 0.02) * np.clip(1.25 - xr * 1.1, 0, 1)   # dark wash behind the number
    a = a * (1 - 0.62 * band) * (0.8 + 0.2 * (1 - yy)) * (1 - 0.5 * np.exp(-yy / 0.06))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ORANGE = (255, 138, 0, 255)
    X = 960
    d.line((X, 0, X, H), fill=(255, 255, 255, 140), width=2)
    for k in range(0, H, 24):
        L = 44 if (k // 24) % 5 == 0 else 20
        d.line((X - L, k, X, k), fill=(255, 255, 255, 170 if L > 20 else 100), width=2)
    for k, lab in ((240, "2,500 HRS"), (720, "200 DAYS"), (1200, "7 SITES"), (1680, "2021")):
        d.text((X - 60, k - 10), lab, font=MONO(20), fill=(255, 255, 255, 150), anchor="rm")
    my = 1110
    d.polygon([(X + 2, my), (X + 34, my - 18), (X + 34, my + 18)], fill=ORANGE)
    d.line((70, my, X - 8, my), fill=ORANGE, width=3)
    d.text((70, my - 260), "200", font=font("Black", 250), fill=(255, 255, 255, 255))
    d.text((76, my + 22), "ACCIDENT-FREE DAYS", font=font("Bold", 46), fill=ORANGE)
    d.text((70, 90), "AERIAL INFRA", font=font("Bold", 36), fill=(255, 255, 255, 255))
    d.text((70, 136), "2026 · GOING UP", font=font("Medium", 28), fill=(255, 255, 255, 200))
    return Image.alpha_composite(img, ov).convert("RGB")

# ---------- C: Duotone cut-paper ----------
def frame_c():
    BLUE = np.array([22, 56, 170], np.float32); CREAM = np.array([245, 238, 222], np.float32)
    ph = cover(P.format(4), W, 1180, fy=0.4)
    g = np.asarray(ph.convert("L")).astype(np.float32) / 255
    g = np.clip((g - .2) / .7, 0, 1)[..., None]
    duo = BLUE * (1 - g) + CREAM * g
    # halftone dots on the shadows
    yy, xx = np.mgrid[0:1180, 0:W]
    cell = 9; cx = (xx % cell) - cell / 2; cy = (yy % cell) - cell / 2
    r = (1 - g[..., 0]) * cell * 0.55
    dots = (cx ** 2 + cy ** 2 < r ** 2)[..., None]
    duo = np.where(dots, BLUE * 0.75, duo)
    canvas = Image.new("RGB", (W, H), tuple(CREAM.astype(int)))
    card = Image.fromarray(duo.astype(np.uint8))
    mask = Image.new("L", card.size, 0); ImageDraw.Draw(mask).polygon([(0, 40), (W, 0), (W, 1140), (0, 1180)], fill=255)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(0, 300), (W, 260), (W, 1420), (0, 1460)], fill=(0, 0, 0, 90))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(18)))
    canvas.paste(card, (0, 250), mask)
    d = ImageDraw.Draw(canvas); ORANGE = (255, 112, 31)
    d.text((50, 1400), "+2", font=font("Black", 330), fill=ORANGE)
    d.text((600, 1500), "SPIDERS JOINED\nTHE FAMILY", font=font("Black", 52), fill=tuple(BLUE.astype(int)), spacing=6)
    d.text((600, 1670), "fleet of 5 · 2026", font=font("Medium", 34), fill=tuple(BLUE.astype(int)))
    d.text((60, 90), "AERIAL INFRA", font=font("Black", 52), fill=tuple(BLUE.astype(int)))
    d.text((60, 160), "THE 2026 EDIT", font=font("Medium", 30), fill=ORANGE)
    for k, c in enumerate(["DUBAI", "SINGAPORE", "NEPAL", "INDIA"]):
        x = 640 + (k % 2) * 210; y = 90 + (k // 2) * 56
        d.rounded_rectangle((x, y, x + 196, y + 44), 22, outline=tuple(BLUE.astype(int)), width=3)
        d.text((x + 98, y + 22), c, font=font("Bold", 22), fill=tuple(BLUE.astype(int)), anchor="mm")
    return canvas.convert("RGB")

out = sys.argv[1]
fr = [frame_a(), frame_b(), frame_c()]
for k, f in zip("ABC", fr): f.save(f"{out}/style_{k}.jpg", quality=92)
board = Image.new("RGB", (3 * 540 + 4 * 30, 960 + 60), (24, 24, 24))
for k, f in enumerate(fr): board.paste(f.resize((540, 960), Image.LANCZOS), (30 + k * 570, 30))
board.save(f"{out}/style_board.jpg", quality=90)
