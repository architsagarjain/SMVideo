"""Christmas end screen v2: the clean plate (no text) with the headline and heart divider typeset on top, matching the
earlier design, then revealed with soft feathered wipes, falling snow, twinkling lights and a slow push-in.
Usage: python3 animate_end2.py PLATE.png OUT.mp4 [--stills t1,t2 DIR]"""
import sys, math, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PLATE, OUT = sys.argv[1], sys.argv[2]; W, H, FPS, DUR = 1080, 1920, 24, 8.0
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
plate = np.asarray(Image.open(PLATE).convert("RGB")).astype(np.float32) / 255
TXT = (250, 238, 212); GOLD = (232, 172, 62)
SS = 3  # supersample

FACE = os.environ.get("FACE", "gelasio")
FILES = {"playfair": ("PlayfairDisplay-Var.ttf", "PlayfairDisplay-Italic-Var.ttf", 500), "gelasio": ("Gelasio[wght].ttf", "Gelasio-Italic[wght].ttf", 500)}
def font(it, size, w=None):
    r, i, wd = FILES[FACE]; f = ImageFont.truetype(os.path.join(FONTS, i if it else r), int(size * SS))
    f.set_variation_by_axes([w or wd]); return f

def line_layer(parts, size, cx, y):
    """RGBA float layer of one line, centred on cx, drawn with its text origin at y; returns (layer, x0, x1)."""
    fs = [font(it, size * ((1.065 if FACE == "playfair" else 1.0) if it else 1)) for _, it in parts]
    tw = sum(f.getlength(t) for (t, _), f in zip(parts, fs))
    im = Image.new("RGBA", (W * SS, 200 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = cx * SS - tw / 2
    base = max(f.getmetrics()[0] for f in fs)
    for (t, _), f in zip(parts, fs):
        d.text((x, 30 * SS + base - f.getmetrics()[0]), t, font=f, fill=TXT + (255,)); x += f.getlength(t)
    a = np.asarray(im.resize((W, 200), Image.LANCZOS)).astype(np.float32) / 255
    r0 = int(np.where(a[..., 3].max(1) > .5)[0][0]); top = y - r0      # y = target top of the ink
    out = np.zeros((H, W, 4), np.float32); out[top:top + 200] = a
    # soft shadow for depth, like the painted original
    sh = cv2.GaussianBlur(out[..., 3], (0, 0), 6) * .35
    return out, sh, (cx - tw / SS / 2, cx + tw / SS / 2)

SZ = {"playfair": 85, "gelasio": 83}[FACE]
LINES = [line_layer([("Find someone", 0)], SZ, 543, 477),
         line_layer([("to spend every", 0)], SZ, 543, 570),
         line_layer([("Christmas", 1), (" with.", 0)], SZ, 551, 664)]

def divider():
    im = Image.new("RGBA", (W * SS, 80 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 40 * SS
    for x0, x1 in ((305, 492), (588, 775)):
        d.rounded_rectangle((x0 * SS, y - 2 * SS, x1 * SS, y + 2 * SS), 2 * SS, fill=GOLD + (255,))
    a = np.asarray(im.resize((W, 80), Image.LANCZOS)).astype(np.float32) / 255
    hm = Image.new("RGBA", (W * SS, 80 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(hm); cx, cy, r = 540 * SS, 36 * SS, 19 * SS
    d.ellipse((cx - r, cy - r * .9, cx, cy + r * .1), fill=GOLD + (255,)); d.ellipse((cx, cy - r * .9, cx + r, cy + r * .1), fill=GOLD + (255,))
    d.polygon([(cx - r * .98, cy - r * .25), (cx + r * .98, cy - r * .25), (cx, cy + r * 1.1)], fill=GOLD + (255,))
    h = np.asarray(hm.resize((W, 80), Image.LANCZOS)).astype(np.float32) / 255
    L = np.zeros((H, W, 4), np.float32); L[760:840] = a; Hh = np.zeros((H, W, 4), np.float32); Hh[760:840] = h
    return L, Hh
DIV, HEART = divider()

# twinkle on the tree and garland lights (never on the logo or the text area)
L = cv2.cvtColor((plate * 255).astype(np.uint8), cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32)
pts = ((L > 215) & (plate[..., 0] > .78)).astype(np.float32); pts[130:900, 330:930] = 0; pts[:, 420:660] *= 0
tw = cv2.GaussianBlur(pts, (0, 0), 3) * 2.5
rng = np.random.default_rng(5)
ph = cv2.resize(cv2.GaussianBlur(rng.random((H // 40 + 1, W // 40 + 1)).astype(np.float32), (0, 0), 1), (W, H)) * 40
SNOW = rng.random((0 if os.environ.get("NOZOOM") else 140, 4)); XX = np.arange(W, dtype=np.float32)[None, :]

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def over(img, lay, a, shadow=None, dy=0.0):
    if dy:
        M = np.float32([[1, 0, 0], [0, 1, dy]]); lay = cv2.warpAffine(lay, M, (W, H))
        if shadow is not None: shadow = cv2.warpAffine(shadow, M, (W, H))
    if shadow is not None: img *= 1 - (shadow * a)[..., None] * .8
    al = lay[..., 3:4] * a[..., None] if isinstance(a, np.ndarray) else lay[..., 3:4] * a
    img[:] = img * (1 - al) + lay[..., :3] * al

def frame(t):
    img = plate.copy()
    k = .5 + .5 * np.sin(t * 3.2 + ph); img += (tw * (.10 + .22 * k))[..., None] * np.array([1, .8, .45], np.float32)
    for i, (lay, sh, (x0, x1)) in enumerate(LINES):
        s = 1.0 + .75 * i; p = (t - s) / 1.25
        if p <= 0: continue
        feather = 160.0; front = x0 - feather + (x1 - x0 + 2 * feather) * ease(p)
        a = np.clip((front - XX) / feather, 0, 1) * np.ones((H, 1), np.float32) * ease(p * 1.6)
        over(img, lay, a, sh, dy=14 * (1 - eout(p)))
    p = (t - 3.4) / .9
    if p > 0:
        half = 250 * eout(p); a = np.clip((half - np.abs(XX - 540)) / 30, 0, 1) * np.ones((H, 1), np.float32)
        over(img, DIV, a)
        q = eout((t - 3.25) / .6); pop = 1 + .25 * math.exp(-((t - 3.6) / .18) ** 2)
        if q > 0:
            hl = HEART
            if abs(pop - 1) > .01: M = cv2.getRotationMatrix2D((540, 798), 0, pop); hl = cv2.warpAffine(HEART, M, (W, H))
            over(img, hl, q)
    o = np.zeros((H, W), np.float32)
    for x0_, y0_, sp, sz in SNOW:
        y = (y0_ * H + t * (60 + 90 * sp)) % H; x = (x0_ * W + 25 * math.sin(t * .8 + 6 * y0_)) % W
        cv2.circle(o, (int(x), int(y)), int(2 + 4 * sz), 1.0, -1, cv2.LINE_AA)
    o = cv2.GaussianBlur(o, (0, 0), 1.6) * .55
    img = img * (1 - o[..., None]) + np.array([1, .97, .92], np.float32) * o[..., None]
    z = 1 + (0 if os.environ.get("NOZOOM") else .055) * ease(t / DUR); M = cv2.getRotationMatrix2D((540, 860), 0, z)
    return np.clip(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), 0, 1)

if len(sys.argv) > 3 and sys.argv[3] == "--stills":
    os.makedirs(sys.argv[5], exist_ok=True)
    for t in map(float, sys.argv[4].split(",")): cv2.imwrite(f"{sys.argv[5]}/t{t:05.2f}.jpg", cv2.cvtColor((frame(t) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): p.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("ok")
