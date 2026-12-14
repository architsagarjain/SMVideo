import sys, os
sys.path.insert(0, "/home/user/SMVideo/kundli_reel")
import kundli as K
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F = "/home/user/SMVideo/fonts/"
def fnt(name, size, axes=None):
    f = ImageFont.truetype(F + name, size)
    if axes: f.set_variation_by_axes(axes)
    return f
def layer(lines, maxw=980):
    """lines: list of (text, font, color_grad_or_fill, track). returns RGBA float, centred lines."""
    rend = []
    for txt, f, col, tr in lines:
        w = sum(f.getlength(c) + tr for c in txt) - tr if tr else f.getlength(txt)
        asc, desc = f.getmetrics(); rend.append((txt, f, col, tr, w, asc + desc))
    Wd = int(max(r[4] for r in rend)) + 80; Hd = int(sum(r[5] for r in rend) * .92) + 80
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 40
    masks = []
    for txt, f, col, tr, w, h in rend:
        m = Image.new("L", (Wd, Hd), 0); dm = ImageDraw.Draw(m); x = (Wd - w) / 2
        if tr:
            for c in txt: dm.text((x, y), c, font=f, fill=255); x += f.getlength(c) + tr
        else: dm.text((x, y), txt, font=f, fill=255)
        masks.append((np.asarray(m).astype(np.float32) / 255, col, y, h)); y += h * .92
    a = np.zeros((Hd, Wd, 4), np.float32)
    for m, col, y0, h in masks:
        if isinstance(col[0], tuple):
            g0, g1 = np.array(col[0]) / 255, np.array(col[1]) / 255
            t = np.clip((np.arange(Hd) - y0) / h, 0, 1)[:, None, None]; c = g0 + (g1 - g0) * t
        else: c = np.array(col)[None, None] / 255
        a[..., :3] = a[..., :3] * (1 - m[..., None]) + c * m[..., None]; a[..., 3] = np.maximum(a[..., 3], m)
    sh = np.zeros_like(a); sh[..., 3] = np.clip(cv2.GaussianBlur(a[..., 3], (0, 0), 9) * .8, 0, 1)
    return K.over_rgba(sh, a)
GG = ((255, 238, 196), (228, 166, 76)); CR = (255, 246, 236)
OPTS = {
 "1  Cinzel (regal, all caps)": lambda a, b, s: [(a.upper(), fnt("Cinzel[wght].ttf", int(92*s), [700]), GG, 2), (b.upper(), fnt("Cinzel[wght].ttf", int(92*s), [700]), GG, 2)],
 "2  Cormorant Garamond Italic": lambda a, b, s: [(a, fnt("CormorantGaramond-Italic[wght].ttf", int(150*s), [600]), GG, 0), (b, fnt("CormorantGaramond-Italic[wght].ttf", int(150*s), [600]), GG, 0)],
 "3  Great Vibes script + Cinzel": lambda a, b, s: [(a, fnt("GreatVibes-Regular.ttf", int(170*s)), GG, 0), (b.upper(), fnt("Cinzel[wght].ttf", int(70*s), [600]), CR, 8)],
 "4  Bodoni Moda Italic (editorial)": lambda a, b, s: [(a, fnt("BodoniModa-Italic[opsz,wght].ttf", int(118*s), [96, 600]), GG, 0), (b, fnt("BodoniModa-Italic[opsz,wght].ttf", int(118*s), [96, 600]), GG, 0)],
 "5  Montserrat Bold (modern)": lambda a, b, s: [(a.upper(), fnt("Montserrat[wght].ttf", int(96*s), [800]), GG, 4), (b.upper(), fnt("Montserrat[wght].ttf", int(62*s), [500]), CR, 14)],
 "6  Italiana (thin luxe)": lambda a, b, s: [(a.upper(), fnt("Italiana-Regular.ttf", int(120*s)), GG, 10), (b.upper(), fnt("Italiana-Regular.ttf", int(120*s)), GG, 10)],
}
# base frames
K.title_kitne = lambda img, t: None
chart = K.scene_B(5.7)
cp = K.clip("e1").at(.1 + .4); cp = K.grade(cp, warm=.04, con=1.05, sat=1.06); cp = K.zoom(cp, 1.08)
cp = K.vignette(cp, .45); cp = K.bottom_shade(cp, 1050, .62)
tiles = []
for name, fn in OPTS.items():
    a = chart.copy(); K.paste(a, layer(fn("Kitne", "gun mile?", 1.0)), K.W / 2, 400)
    b = cp.copy(); K.paste(b, layer(fn("Gun bhi milenge…", "aur dil bhi.", .62)), K.W / 2, 1360)
    K.paste(b, K.pill("29/36 GUNA  ·  GOOD MATCH", h=70, fs=28), K.W / 2, 1640)
    pair = np.concatenate([a, np.zeros((K.H, 30, 3), np.float32), b], 1)
    im = Image.fromarray((np.clip(pair, 0, 1) * 255).astype(np.uint8)).resize((720, int(K.H * 720 / pair.shape[1])), Image.LANCZOS)
    lab = Image.new("RGB", (720, 60), (24, 10, 16)); ImageDraw.Draw(lab).text((10, 12), name, font=fnt("Poppins-SemiBold.ttf", 30), fill=(242, 190, 98))
    t = Image.new("RGB", (720, 60 + im.size[1]), (24, 10, 16)); t.paste(lab, (0, 0)); t.paste(im, (0, 60)); tiles.append(t)
w, h = tiles[0].size; B = Image.new("RGB", (3 * w + 40, 2 * h + 30), (24, 10, 16))
for i, t in enumerate(tiles): B.paste(t, (10 + (i % 3) * (w + 10), 10 + (i // 3) * (h + 10)))
B.save(sys.argv[1], quality=90); print(B.size)
