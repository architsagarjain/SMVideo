"""SDR option still for the Priya v2 reel, composited like the HDR export (layers + her matte).
Usage: python3 scripts/priya_v2_still.py <frame> '<props json>' <out.png> [scale]"""
import json, subprocess, sys, os, tempfile
import numpy as np, cv2

f, props, out = int(sys.argv[1]), json.loads(sys.argv[2]), sys.argv[3]
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
W, H, FPS = 1080, 1920, 30
S0, G = 53.62, 11.2
t = f / FPS
GAP0, GAP1 = round(S0 * FPS), round((S0 + G) * FPS)
fi = f if f < GAP0 else (GAP0 - 1 if f < GAP1 else min(2224, f - GAP1 + GAP0))
plan = json.load(open('src/priya/v2plan.json'))
z = next((p['s'] for p in plan['zoom'] if p['a'] <= t < p['b']), 1.0)
M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 900]])

def grab(path, idx, gray=False):
    vf = f"select=eq(n\\,{idx}),scale={W}:{H}" + (',format=gray' if gray else '')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray' if gray else 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape((H, W) if gray else (H, W, 3))

foot = grab('public/priya/footage_1080.mp4', fi).astype(np.float32) / 255
alpha = grab('out/priya_alpha_720.mp4', fi, True).astype(np.float32) / 255
base = cv2.warpAffine(foot, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
m = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]

tmp = tempfile.mkdtemp()
def layer(name):
    p = os.path.join(tmp, name + '.png')
    subprocess.run(['npx', 'remotion', 'still', 'PriyaV2', p, f'--frame={f}', '--image-format=png', '--log=error', f'--props={json.dumps({**props, "layer": name})}'], check=True, stdin=subprocess.DEVNULL)
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return im[..., [2, 1, 0, 3]].astype(np.float32) / 255
def over(b, l):
    a = l[..., 3:4]
    return l[..., :3] * a + b * (1 - a)

bh = layer('behind')
base = base * m + over(base, bh) * (1 - m)
if props.get('stickerMode', 'cutout') == 'cutout' and 27.21 <= t <= 29.9:
    k = min(1.0, (t - 27.21) / 0.2) * (1 - min(1.0, max(0.0, (t - 29.6) / 0.3)))
    mb = (m[..., 0] > 0.5).astype(np.uint8)
    ring = cv2.dilate(mb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))).astype(np.float32)
    ring = cv2.GaussianBlur(ring, (0, 0), 1.2)[..., None]
    o = np.clip(ring - m, 0, 1) * k
    base = base * (1 - o) + o
base = over(base, layer('front'))
base = over(base, layer('top'))
img = (np.clip(base, 0, 1) * 255).astype(np.uint8)
if scale != 1: img = cv2.resize(img, (int(W * scale), int(H * scale)), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, img[..., ::-1])
print('wrote', out)
