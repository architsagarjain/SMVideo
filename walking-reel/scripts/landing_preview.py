"""SDR preview stills of the landing video with the behind-her text, before the long HDR render.
Renders the back / gfx / media layers as stills, mattes the proxy frame with RVM, composites like landing_hdr.py.
Usage: python3 scripts/landing_preview.py <rvm code dir> <rvm weights> <out_dir> <frame> [<frame> ...]
"""
import json, os, subprocess, sys
import numpy as np, cv2, torch

code, weights, out = sys.argv[1:4]
frames = [int(x) for x in sys.argv[4:]]
sys.path.insert(0, code)
from model import MattingNetwork
net = MattingNetwork('mobilenetv3').eval(); net.load_state_dict(torch.load(weights, map_location='cpu'))
P = json.load(open('src/landing/plan.json'))
S0, G = P['S0'], P['G']
OX, OY = P['origin']
os.makedirs(out, exist_ok=True)
for L in ('back', 'gfx', 'media'):
    os.makedirs(f'{out}/{L}', exist_ok=True)
    subprocess.run(['node', 'scripts/stills.mjs', 'Landing', f'{out}/{L}', json.dumps({'layer': L}), '1'] + [str(f) for f in frames], check=True, stdout=subprocess.DEVNULL)

def rgba(p):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
    if im.shape[2] == 3: im = np.dstack([im, np.ones(im.shape[:2], np.float32)])
    return im

for f in frames:
    t = f / 30
    ts = t if t < S0 else (None if t < S0 + G else t - G)
    if ts is None: base = np.zeros((1080, 1920, 3), np.float32); m = np.zeros((1080, 1920, 1), np.float32)
    else:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ts:.3f}', '-i', 'public/landing/footage_1080.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        base = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3).astype(np.float32) / 255
        with torch.no_grad():
            x = torch.from_numpy(base[..., ::-1].copy()).permute(2, 0, 1).unsqueeze(0)
            pha = net(x, downsample_ratio=0.4)[1]
        m = pha[0, 0].numpy()[..., None]
        s = next((z['s'] for z in P['zoom'] if z['a'] <= t < z['b']), 1.0)
        if s != 1.0:
            M = np.float32([[s, 0, (1 - s) * OX], [0, s, (1 - s) * OY]])
            base = cv2.warpAffine(base, M, (1920, 1080), borderMode=cv2.BORDER_REPLICATE)
            m = cv2.warpAffine(m, M, (1920, 1080), borderMode=cv2.BORDER_REPLICATE)[..., None]
    name = f'f{f:05d}.png'
    comp = base.copy()
    for L in ('back', 'gfx', 'media'):
        lay = rgba(f'{out}/{L}/{name}'); a = lay[..., 3:4]
        comp = lay[..., :3] * a + comp * (1 - a)
        if L == 'back': comp = base * m + comp * (1 - m)
    cv2.imwrite(f'{out}/{name}', (np.clip(comp, 0, 1) * 255).astype(np.uint8))
    print('preview', f, flush=True)
