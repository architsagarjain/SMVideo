"""python3 tools/overlay.py RENDERS_DIR OUTDIR : adds the flat lettering to the key frames"""
import sys, cv2, numpy as np
sys.path.insert(0, 'tools'); from shots import E_CAM, crane_quad
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, O = sys.argv[1:3]; F = lambda s, w=800: ImageFont.truetype(f'assets/outfit-{w}.ttf', s)
def text(im, xy, t, f, sh=110):
    s = Image.new('RGBA', im.size, 0); ImageDraw.Draw(s).text((xy[0], xy[1] + 4), t, font=f, fill=(6, 12, 60, sh), anchor='ls'); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(im).text(xy, t, font=f, fill='white', anchor='ls')
def lay(im, cam):
    q = np.float32(crane_quad(cam))
    for n in ('x900_shadow', 'x900'):
        c = cv2.cvtColor(cv2.imread(f'assets/{n}.png', -1), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255; h, w = c.shape[:2]; c[..., :3] *= c[..., 3:]; k = np.linalg.norm(q[1] - q[0]) / w; c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = c.shape[:2]
        c = cv2.warpPerspective(c, cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q), im.size, flags=cv2.INTER_CUBIC); b = np.asarray(im.convert('RGB')).astype(np.float32) / 255; im = Image.fromarray((np.clip(b * (1 - c[..., 3:]) + c[..., :3] * (np.float32([1, .985, .95]) if n == 'x900' else 1), 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    return im
N = {'A': '1_last_page', 'B': '2_it_folds', 'C': '3_it_flies', 'D': '4_it_opens', 'E': '5_the_wish'}
import os
for k, n in N.items():
    if not os.path.exists(f'{D}/{k}.png'): print('missing', k); continue
    im = Image.open(f'{D}/{k}.png').convert('RGBA')
    if k == 'C': text(im, (64, 136), 'May your year', F(106)); text(im, (64, 244), 'take flight', F(106))
    if k == 'E':
        im = im.resize((1080, 1350), Image.LANCZOS); im = lay(im, E_CAM)
        L = Image.open('assets/express-cranes-logo.png').convert('RGBA'); w = 620; L = L.resize((w, round(w * L.height / L.width)), Image.LANCZOS); im.alpha_composite(L, ((1080 - w) // 2, 1262 - L.height // 2))
    im.convert('RGB').save(f'{O}/{n}.jpg', quality=94)
