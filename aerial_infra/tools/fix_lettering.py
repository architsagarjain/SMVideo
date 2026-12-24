"""Correct two misspelt decals on the AI-cleaned machine images. Only the pixels around each word are touched."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = "assets/equipment_clean/"; K = 6
def fix(name, p0, p1, half, text, font, color, is_text, xpad=5):
    """p0 -> p1: start and end of the word along its baseline direction (image px); half: half the band height."""
    im = cv2.imread(D + name + ".png"); p0, p1 = np.array(p0, float), np.array(p1, float)
    for _ in range(2):                                                          # second pass uses the measured slope
        u = (p1 - p0) / np.linalg.norm(p1 - p0); v = np.array([-u[1], u[0]]); L = np.linalg.norm(p1 - p0) + 2 * xpad
        o = p0 - u * xpad - v * half
        A = np.column_stack([u / K, v / K, o]).astype(np.float32); size = (int(L * K), int(2 * half * K))
        loc = cv2.warpAffine(im, A, size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        m = is_text(loc.astype(int)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5)))
        ys, xs = np.where(m); s = np.polyfit(xs, ys, 1)[0]; p1 = p0 + u * (L - 2 * xpad) + v * s * (L - 2 * xpad)
    x0, x1 = np.percentile(xs, [.2, 99.8]); y0, y1 = np.percentile(ys, [.8, 99.2])
    hole = cv2.dilate(m, np.ones((15, 15))); sm = cv2.resize(loc, None, fx=1 / 3, fy=1 / 3, interpolation=cv2.INTER_AREA)
    bg = cv2.inpaint(sm, cv2.resize(hole, sm.shape[1::-1], interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA); bg = cv2.resize(bg, size, interpolation=cv2.INTER_CUBIC)
    f = ImageFont.truetype(font, 400); b = f.getbbox(text); t = Image.new("L", (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(t).text((-b[0], -b[1]), text, font=f, fill=255)
    t = np.asarray(t.resize((int(x1 - x0), int(y1 - y0)), Image.LANCZOS)); a = np.zeros(m.shape, np.float32); a[int(y0):int(y0) + t.shape[0], int(x0):int(x0) + t.shape[1]] = t / 255.
    a = cv2.GaussianBlur(a, (0, 0), K * .45)[..., None]; new = bg * (1 - a) + np.array(color[::-1]) * a
    Ai = cv2.invertAffineTransform(A); wh = im.shape[1::-1]
    w = cv2.warpAffine(np.maximum(cv2.dilate(hole, np.ones((9, 9))), (a[..., 0] > .02)).astype(np.float32), A, wh, flags=cv2.INTER_AREA)[..., None]
    pre = cv2.GaussianBlur(new.astype(np.float32), (0, 0), K * .4); back = cv2.warpAffine(pre, A, wh, flags=cv2.INTER_LINEAR)
    cv2.imwrite(D + name + ".png", np.clip(im * (1 - w) + back * w, 0, 255).astype(np.uint8)); print(name, "slope", round(s, 3), "box", x0 // K, x1 // K, y0 // K, y1 // K)
blue_on_white = lambda p: (p[..., 0] - p[..., 2] > 45)
blue_on_yellow = lambda p: (p[..., 2] < 150) & (p[..., 0] > 40)
fix("white_side", (647, 322), (704, 434), 11, "ReachMaster", sys.argv[1], (32, 62, 150), blue_on_white)
fix("yellow_front", (467, 514), (524, 369), 7, "AERIAL INFRA EQUIPMENTS", sys.argv[2], (38, 74, 122), blue_on_yellow)
