"""Split the reference post into layers for the Remotion composition (run once).

Writes public/assets/: plate.png (background with logo, text and frame contents removed),
logo.png / title_*.png / desc_*.png (exact lettering from the post as alpha layers),
footer.png (contact bar) and layout.json (positions in the 1080x1080 canvas).
"""
import json, os, sys
import numpy as np, cv2

SRC = sys.argv[1] if len(sys.argv) > 1 else "reference/reference_post.webp"
OUT = "public/assets"
S = 1080 / 1200

ref = cv2.imread(SRC)[..., ::-1]
im = cv2.resize(ref, (1080, 1080), interpolation=cv2.INTER_AREA).astype(np.float32)
lum = im.mean(2)


def b(x0, y0, x1, y1):            # 1200-space box -> 1080-space ints
    return [int(round(v * S)) for v in (x0, y0, x1, y1)]


LOGO = b(400, 34, 800, 144)
LINES = {                         # rows measured on the 1200 px reference
    "title_1": b(150, 852, 1050, 906),
    "title_2": b(150, 909, 1050, 962),
    "desc_1": b(80, 981, 1120, 1016),
    "desc_2": b(80, 1016, 1120, 1051),
    "desc_3": b(80, 1051, 1120, 1082),
}
FRAME = b(57, 161, 1143, 834)
FOOTER_Y = int(round(1106 * S))
COLORS = {"logo": (95, 12, 14), "title": (69, 6, 7), "desc": (33, 33, 33)}

# ---- plate: remove lettering and the frame interior with a smooth normalised-convolution fill
mask = np.zeros(lum.shape, np.uint8)
for (x0, y0, x1, y1) in [LOGO] + list(LINES.values()):
    sub = lum[y0:y1, x0:x1] < 240
    mask[y0:y1, x0:x1] |= sub.astype(np.uint8)
mask = cv2.dilate(mask, np.ones((11, 11), np.uint8))
fx0, fy0, fx1, fy1 = FRAME
mask[fy0 - 6:fy1 + 6, fx0 - 6:fx1 + 6] = 1
mask[FOOTER_Y:] = 0
known = (1 - mask).astype(np.float32)
known[FOOTER_Y - 2:] = 0
fill = np.zeros_like(im); done = np.zeros(lum.shape, bool)
for sg in (8, 20, 45, 90, 180, 360):
    num = cv2.GaussianBlur(im * known[..., None], (0, 0), sg)
    den = cv2.GaussianBlur(known, (0, 0), sg)
    ok = (den > (0.12 if sg < 360 else 1e-6)) & ~done
    fill[ok] = num[ok] / den[ok][:, None]; done |= ok
fill[~done] = im[~done]
mf = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2)[..., None]
plate = im * (1 - mf) + fill * mf
plate[FOOTER_Y:] = im[FOOTER_Y:]
cv2.imwrite(f"{OUT}/plate.png", np.clip(plate, 0, 255).astype(np.uint8)[..., ::-1])


def alpha_layer(name, box, color):
    x0, y0, x1, y1 = box
    l = lum[y0:y1, x0:x1]
    bg = plate[y0:y1, x0:x1].mean(2)
    tl = float(np.mean(color))
    a = np.clip((bg - l) / np.maximum(bg - tl, 1), 0, 1)
    a[a < 0.04] = 0
    rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    rgba[..., :3] = color
    rgba[..., 3] = (a * 255).round()
    cv2.imwrite(f"{OUT}/{name}.png", cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    return dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0)


layout = {"logo": alpha_layer("logo", LOGO, COLORS["logo"])}
for k, bx in LINES.items():
    layout[k] = alpha_layer(k, bx, COLORS["title" if k.startswith("title") else "desc"])
cv2.imwrite(f"{OUT}/footer.png", im[FOOTER_Y:].astype(np.uint8)[..., ::-1])
layout["footer"] = dict(x=0, y=FOOTER_Y, w=1080, h=1080 - FOOTER_Y)
fx0, fy0, fx1, fy1 = [57 * S, 161 * S, 1143 * S, 834 * S]
layout["frame"] = dict(x=round(fx0, 1), y=round(fy0, 1), w=round(fx1 - fx0, 1), h=round(fy1 - fy0, 1), radius=22, border=3)
json.dump(layout, open(f"{OUT}/layout.json", "w"), indent=1)
print(json.dumps(layout))
