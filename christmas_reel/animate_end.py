"""Animates the Christmas end screen: text and logo are lifted off a clean plate and revealed in turn,
with a slow push-in, falling snow and twinkling tree lights. Usage: python3 animate_end.py END.png OUT.mp4 [--stills t1,t2 DIR]"""
import sys, math, subprocess, os
import numpy as np, cv2
SRC, OUT = sys.argv[1], sys.argv[2]; W, H, FPS, DUR = 1080, 1920, 24, 8.0
im = cv2.cvtColor(cv2.imread(SRC), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
L = cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32)
bgL = cv2.morphologyEx(L, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
bgL = cv2.GaussianBlur(bgL, (0, 0), 4)
r, g, b = im[..., 0] * 255, im[..., 1] * 255, im[..., 2] * 255

def box(y0, y1, x0=150, x1=930):
    m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True; return m
bright = (L - bgL) > 14
red = (r > 110) & (r - g > 60) & (r - b > 30)
gold = (r > 150) & (r - b > 70) & (g > 100)
masks = {
    "logo": (red | ((L - bgL) < -12)) & box(60, 385, 380, 700),
    "l1": bright & box(455, 565, 236, 900), "l2": bright & box(565, 652, 236, 900), "l3": bright & box(652, 750, 236, 935),
    "div": (gold | bright) & box(772, 830, 290, 790),
}
# first pass: inpaint whole text boxes to get a plate, then each layer = pixels that differ from that plate
rect = np.zeros((H, W), np.uint8)
for k, m in masks.items():
    ys, xs = np.where(m)
    if len(ys): rect[max(0, ys.min() - 12):ys.max() + 12, max(0, xs.min() - 14):xs.max() + 14] = 1
if True:
    ys, xs = np.where(masks["l1"] | masks["l2"] | masks["l3"]); rect[455:752, 236:935] = 1
plate = cv2.inpaint((im * 255).astype(np.uint8), rect, 15, cv2.INPAINT_TELEA).astype(np.float32) / 255
hm = cv2.GaussianBlur(rect.astype(np.float32), (0, 0), 10)[..., None]
plate = plate * (1 - hm) + cv2.GaussianBlur(plate, (0, 0), 22) * hm
diff = np.abs(im - plate).max(2) * rect
lay = {}
for k, m in masks.items():
    ys, xs = np.where(m); reg = np.zeros((H, W), np.float32)
    if k in ("l1", "l2", "l3"): y0, y1 = {"l1": (455, 565), "l2": (565, 652), "l3": (652, 752)}[k]; reg[y0:y1, 236:935] = 1
    else: reg[max(0, ys.min() - 12):ys.max() + 12, max(0, xs.min() - 14):xs.max() + 14] = 1
    a = np.clip((diff - .03) / .06, 0, 1) * reg
    lay[k] = cv2.GaussianBlur(a, (0, 0), .8)
clean = plate; hm = hm
# grain so the patched wall matches the painted texture
rng = np.random.default_rng(5); clean += (rng.standard_normal((H, W, 1)).astype(np.float32) * .012) * hm
# tree-light sparkle mask (bright warm points on the left tree and the garland)
pts = ((L > 215) & (r > 200)).astype(np.float32); pts[:, 330:930] *= 0; pts[:120] = ((L[:120] > 215) & (r[:120] > 200)); pts[rect > 0] = 0
tw = cv2.GaussianBlur(pts, (0, 0), 3) * 2.5
tw_phase = cv2.GaussianBlur(rng.random((H // 40 + 1, W // 40 + 1)).astype(np.float32), (0, 0), 1)
tw_phase = cv2.resize(tw_phase, (W, H), interpolation=cv2.INTER_LINEAR) * 40
SNOW = rng.random((140, 4))

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def shift(a, dy):
    M = np.float32([[1, 0, 0], [0, 1, dy]]); return cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_CONSTANT)

def frame(t):
    img = clean.copy()
    k = .5 + .5 * np.sin(t * 3.2 + tw_phase); img += (tw * (.10 + .22 * k))[..., None] * np.array([1, .8, .45], np.float32)
    def reveal(key, s, d=.9, rise=26):
        p = eout((t - s) / d)
        if p <= 0: return
        a = lay[key] * p; dy = rise * (1 - p)
        a2 = shift(a, dy); src = shift(im, dy) if dy > .3 else im
        img[:] = img * (1 - a2[..., None]) + src * a2[..., None]
    reveal("logo", .3, 1.2, 18); reveal("l1", 1.3); reveal("l2", 1.85); reveal("l3", 2.4)
    # divider grows out from the heart
    p = ease((t - 3.2) / .8)
    if p > 0:
        a = lay["div"].copy(); half = 250 * p; a[:, :int(540 - half)] = 0; a[:, int(540 + half):] = 0
        img[:] = img * (1 - a[..., None]) + im * a[..., None]
    # falling snow, soft
    over = np.zeros((H, W), np.float32)
    for x0, y0, sp, sz in SNOW:
        y = (y0 * H + t * (60 + 90 * sp)) % H; x = (x0 * W + 25 * math.sin(t * .8 + 6 * y0)) % W
        cv2.circle(over, (int(x), int(y)), int(2 + 4 * sz), 1.0, -1, cv2.LINE_AA)
    over = cv2.GaussianBlur(over, (0, 0), 1.6) * .55
    img = img * (1 - over[..., None]) + np.array([1, .97, .92], np.float32) * over[..., None]
    z = 1 + .055 * ease(t / DUR); M = cv2.getRotationMatrix2D((540, 860), 0, z)
    img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return np.clip(img, 0, 1)

if len(sys.argv) > 3 and sys.argv[3] == "--stills":
    os.makedirs(sys.argv[5], exist_ok=True)
    for t in map(float, sys.argv[4].split(",")): cv2.imwrite(f"{sys.argv[5]}/t{t:05.2f}.jpg", cv2.cvtColor((frame(t) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): p.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("ok")
