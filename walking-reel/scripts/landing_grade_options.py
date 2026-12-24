import sys, os, numpy as np, cv2
os.environ.pop('GRADE_STOPS', None)   # start from the original, ungraded footage
sys.argv = ['x', 'out/landing6/gsample', 'x', 'x']
src = open('scripts/landing_hdr.py').read()
exec(src[:src.index('enc = subprocess.Popen')])
FR = int(os.environ.get('FR', '180'))
foot = footage_frames(); mat = matte_frames()
for i in range(FR + 1):
    fr = next(foot); m = next(mat)
gfx = layer_frames('out/landing6/gsample/gfx.webm')
for i in range(FR + 1): g = next(gfx)
m = cv2.erode(m, np.ones((9, 9), np.uint8)); m = cv2.GaussianBlur(m.astype(np.float32) / 255.0, (0, 0), 3)[..., None]   # 1 = her, edge pulled in so no light halo
L = hlg_inv(np.clip(fr, 0, 1))
Hh, Ww = L.shape[:2]
yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
r = np.sqrt(((xx - 960) / 960) ** 2 + ((yy - 470) / 640) ** 2)
vign = np.clip((r - 0.35) / 0.75, 0, 1)[..., None]
Y = lambda x: (x * LUMA).sum(-1, keepdims=True)
def bg(Lb): return Lb * m + Lb * 0  # placeholder
def comp(Lbg):  # her untouched, background replaced
    return Lbg * (1 - m) + L * m
blurL = cv2.GaussianBlur(L, (0, 0), 7)
def look(lift, dark, sat=1.0, blur=0, vig=0):
    """lift = stops brighter (whole frame), dark = stops darker behind her, sat = colour, blur = bg softness, vig = darker edges"""
    Lx = L * 2 ** lift
    if sat != 1.0: Lx = Y(Lx) + (Lx - Y(Lx)) * sat
    B = cv2.GaussianBlur(Lx, (0, 0), blur) if blur else Lx
    out = B * 2 ** -dark * (1 - m) + Lx * m
    if vig: out = out * (1 - (1 - 2 ** -vig) * vign * (1 - m))
    return out
NOW = look(0.35, 1.4)           # the approved look (option 5): she is a touch brighter, the room behind darker
BASE = look(0.35, float(os.environ.get('BG', '2.0')))   # same, with the room behind her darker still
def grade(Lx, warm=0.0, tint=0.0, con=1.0, sat=1.0, lift=0.0, split=0.0, skin=0.0):
    """colour looks on her footage, in linear light. warm: amber/blue balance, tint: magenta/green,
    con: contrast around her skin level, sat: colour, lift: milky blacks, split: teal shadows + warm highlights,
    skin: warm glow on her only (through the matte)"""
    L = Lx * np.float32([1 + warm + tint * 0.5, 1 - tint, 1 - warm + tint * 0.5])
    Yv = Y(L) + 1e-6
    if con != 1.0:
        p = 0.06
        L = L * ((p * (Yv / p) ** con) / Yv)
    if sat != 1.0:
        Yv = Y(L); L = Yv + (L - Yv) * sat
    if split:
        Yv = Y(L); w = np.clip(Yv / 0.12, 0, 1)
        L = L * (1 + split * (w * np.float32([0.6, 0.15, -0.5]) + (1 - w) * np.float32([-0.4, 0.1, 0.5])))
    if lift:
        L = L * (1 - lift) + lift * 0.02
    if skin:
        L = L * (1 + skin * m * np.float32([0.6, 0.15, -0.35]))
    return np.maximum(L, 0)
OPTS = [
 ('Now (current video)', NOW),
 ('Darker background, no colour change', BASE),
 ('1. Warm natural', grade(BASE, warm=0.05)),
 ('2. Golden', grade(BASE, warm=0.10, sat=1.08)),
 ('3. Cool clean', grade(BASE, warm=-0.05)),
 ('4. Crisp contrast', grade(BASE, con=1.15)),
 ('5. Soft and airy', grade(BASE * 1.06, con=0.88, sat=0.94)),
 ('6. Rich colour', grade(BASE, sat=1.25)),
 ('7. Cinematic teal and warm', grade(BASE, split=0.22, con=1.06)),
 ('8. Film matte', grade(BASE, lift=0.35, sat=0.9, warm=0.03)),
 ('9. Warm + contrast + colour', grade(BASE, warm=0.05, con=1.1, sat=1.12)),
 ('10. Warm glow on her skin', grade(BASE, skin=0.12, sat=1.05)),
]
from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
tiles, faces = [], []
for name, Lx in OPTS:
    e = hlg_oetf(np.clip(Lx, 0, None)).astype(np.float32)
    e = over(e, g, LIFT)
    raw = (np.clip(e, 0, 1) * 65535).astype('<u2').tobytes()
    import subprocess
    out = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', '1920x1080', '-i', '-', '-vf',
        'setparams=color_trc=arib-std-b67:color_primaries=bt2020:colorspace=gbr:range=pc,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=pc,format=rgb24',
        '-f', 'rawvideo', '-'], input=raw, capture_output=True).stdout
    im = Image.frombytes('RGB', (1920, 1080), out)
    tiles.append((name, im.resize((620, 349))))
    faces.append((name, im.crop((640, 120, 1280, 600)).resize((500, 375))))
def sheet(items, tw, th, cols, path):
    rows = (len(items) + cols - 1) // cols
    c = Image.new('RGB', (cols * (tw + 16) + 16, rows * (th + 50) + 16), 'white'); d = ImageDraw.Draw(c)
    for i, (n, im) in enumerate(items):
        x = 16 + (i % cols) * (tw + 16); y = 16 + (i // cols) * (th + 50)
        d.text((x, y), n, fill='black', font=f); c.paste(im, (x, y + 40))
    c.save(path, quality=90)
sheet(tiles, 620, 349, 3, os.environ['OUT'])
sheet(faces, 500, 375, 4, os.environ['OUT_FACE'])
print('ok')
