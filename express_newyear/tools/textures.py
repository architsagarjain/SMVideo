"""Printed pages, facades and backdrops -> .work/tex"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.makedirs('.work/tex', exist_ok=True); T = '.work/tex/'; R = np.random.default_rng(7)
F = lambda s, w=800: ImageFont.truetype(f'assets/outfit-{w}.ttf', s); IND, ORA, PAP = (46, 49, 146), (242, 101, 34), (250, 247, 240)
def fibre(im, a=3.):
    x = np.asarray(im).astype(float); n = R.normal(0, 1, x.shape[:2]); n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float) - 128
    return Image.fromarray((x + n[..., None] * a / 10).clip(0, 255).astype(np.uint8))
def page(num, mon, day, name, c=IND, w=2048):
    im = Image.new('RGB', (w, w), PAP); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, int(w * .15)), fill=ORA); d.text((w / 2, w * .076), mon, font=F(int(w * .092), 700), fill='white', anchor='mm')
    d.text((w / 2, w * .50), num, font=F(int(w * .62)), fill=c, anchor='mm'); d.text((w / 2, w * .885), day, font=F(int(w * .085), 700), fill=c, anchor='mm'); fibre(im).save(T + name)
page('31', 'December 2026', 'Thursday', 'p31.png'); page('1', 'January 2027', 'Friday', 'p1.png', IND)
# facade: dark blue card with rows of cut windows; second image is what glows through
for k in range(5):
    nx, ny = [(5, 14), (4, 10), (7, 16), (3, 12), (6, 9)][k]; s = 96; W, H = nx * s, ny * s
    a = Image.new('RGB', (W, H), 'white'); e = Image.new('RGB', (W, H), 0); da, de = ImageDraw.Draw(a), ImageDraw.Draw(e)
    for i in range(nx):
        for j in range(ny):
            b = (i * s + s * .24, j * s + s * .20, i * s + s * .76, j * s + s * .80); lit = R.random() < .42; da.rectangle(b, fill=(70, 70, 80))
            if lit:
                q = R.uniform(.45, 1); de.rectangle(b, fill=tuple(int(c * q) for c in (255, 176, 84)))
                if R.random() < .35: de.rectangle((b[0], b[1], b[2], b[1] + s * R.uniform(.1, .3)), fill=tuple(int(c * q * .5) for c in (255, 150, 60)))
    a.save(T + f'fa{k}.png'); e.filter(ImageFilter.GaussianBlur(1)).save(T + f'fe{k}.png')
def grad(stops, name, h=1024):
    y = np.linspace(0, 1, h); p = [s[0] for s in stops]; g = np.stack([np.interp(y, p, [s[1][c] for s in stops]) for c in range(3)], 1); Image.fromarray(np.repeat(g[:, None], 64, 1).astype(np.uint8)).save(T + name)
grad([(0, (8, 14, 52)), (.55, (24, 40, 118)), (.85, (58, 74, 170)), (1, (96, 100, 190))], 'night.png'); grad([(0, (46, 70, 168)), (.38, (120, 128, 205)), (.60, (246, 160, 132)), (.76, (255, 158, 74)), (1, (255, 206, 120))], 'dawn.png')

# inside of the page: the client's crane printed exactly where the real one will stand (shots.py), on a sheet of three squares by two
import sys; sys.path.insert(0, 'tools'); from shots import CRANE as K, PANEL as PN
from PIL import ImageEnhance
U = 3000 / (3 * PN); a = Image.new('RGBA', (3000, 2000), PAP + (255,)); w = round(K['w'] * U); h = round(w * 1104 / 2184)
for n in ('x900_shadow', 'x900'):
    c = Image.open(f'assets/{n}.png').resize((w, h), Image.LANCZOS); o = Image.new('RGBA', a.size, 0); o.paste(c, (round((K['x'] - K['w'] / 2 + 1.5 * PN - K['x']) * U), round(2000 - K['z'] * U - h))); a = Image.alpha_composite(a, o)
q = np.asarray(ImageEnhance.Color(a.convert('RGB')).enhance(1.12)).astype(float) * [.97, 1.03, .92]; fibre(Image.fromarray(q.clip(0, 255).astype(np.uint8)), 2).save(T + 'open.png')
b = Image.new('RGB', (1024, 1024), PAP); fibre(b, 2).save(T + 'blank.png'); d = ImageDraw.Draw(b); d.polygon([(1024, 0), (1024, 400), (624, 0)], fill=ORA); d.polygon([(0, 0), (0, 250), (250, 0)], fill=IND); fibre(b, 2).save(T + 'kite.png')
