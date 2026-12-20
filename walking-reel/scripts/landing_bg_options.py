import sys, os, numpy as np, cv2
os.environ['GRADE_STOPS'] = '0.6'; os.environ['GRADE_SAT'] = '1.35'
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
OPTS = [
 ('1. Now', L),
 ('2. Background a little darker', comp(L * 2 ** -1.0)),
 ('3. Background darker', comp(L * 2 ** -1.7)),
 ('4. Background much darker', comp(L * 2 ** -2.5)),
 ('5. Darker + soft blur (depth)', comp(blurL * 2 ** -1.6)),
 ('6. Darker edges (vignette)', L * (1 - (1 - 2 ** -2.6) * vign * (1 - m))),
 ('7. Darker + less colour behind her', comp((Y(L) + (L - Y(L)) * 0.7) * 2 ** -1.6)),
 ('8. Darker + blur + vignette', comp(blurL * 2 ** -1.2) * (1 - (1 - 2 ** -1.6) * vign * (1 - m))),
]
from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
tiles = []
for name, Lx in OPTS:
    e = hlg_oetf(np.clip(Lx, 0, None)).astype(np.float32)
    e = over(e, g, LIFT)
    raw = (np.clip(e, 0, 1) * 65535).astype('<u2').tobytes()
    import subprocess
    out = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', '1920x1080', '-i', '-', '-vf',
        'setparams=color_trc=arib-std-b67:color_primaries=bt2020:colorspace=gbr:range=pc,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=pc,format=rgb24,scale=760:-1',
        '-f', 'rawvideo', '-'], input=raw, capture_output=True).stdout
    tiles.append((name, Image.frombytes('RGB', (760, 428), out)))
c = Image.new('RGB', (2 * 760 + 3 * 16, 4 * (428 + 50) + 16), 'white'); d = ImageDraw.Draw(c)
for i, (n, im) in enumerate(tiles):
    x = 16 + (i % 2) * (760 + 16); y = 16 + (i // 2) * (428 + 50)
    d.text((x, y), n, fill='black', font=f); c.paste(im, (x, y + 42))
c.save(sys.argv_out if False else os.environ['OUT'], quality=88)
print('ok')
