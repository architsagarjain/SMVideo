"""SDR approval still for the Varuna reel, composited like the HDR export (layers + her matte).
Usage: python3 scripts/varuna_still.py <outdir> <scale> <frame> [<frame> ...]
The matte comes from out/varuna_alpha_720.mp4 when that frame is rendered, else RVM is run on the single frame."""
import json, subprocess, sys, os, tempfile
import numpy as np, cv2

OUT, scale, FR = sys.argv[1], float(sys.argv[2]), [int(x) for x in sys.argv[3:]]
W, H, FPS = 1080, 1920, 30
plan = json.load(open('src/varuna/plan.json'))
S0, G = plan['ev']['S0'], plan['ev']['G']
tmp = tempfile.mkdtemp()
for name in ('behind', 'front', 'top'):
    os.makedirs(f'{tmp}/{name}')
    subprocess.run(['node', 'scripts/stills.mjs', 'Varuna', f'{tmp}/{name}', json.dumps({**json.loads(os.environ.get('PROPS', '{}')), 'layer': name}), '1', *map(str, FR)], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
def layer(name):
    im = cv2.imread(f'{tmp}/{name}/f{f:05d}.png', cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return im[..., [2, 1, 0, 3]].astype(np.float32) / 255
def over(b, l):
    a = l[..., 3:4]
    return l[..., :3] * a + b * (1 - a)
for f in FR:
    t = f / FPS
    GAP0, GAP1 = round(S0 * FPS), round((S0 + G) * FPS)
    NSRC = 1247
    fi = f if f < GAP0 else (GAP0 - 1 if f < GAP1 else min(NSRC - 1, f - GAP1 + GAP0))
    z = next((p['s'] for p in plan['zoom'] if p['a'] <= t < p['b']), 1.0)
    M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 900]])
    RVM = '/tmp/claude-0/s/139304453945/scratchpad/rvm'

    def grab(path, idx, w=W, h=H, gray=False):
        vf = f"select=eq(n\\,{idx}),scale={w}:{h}" + (',format=gray' if gray else '')
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray' if gray else 'rgb24', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).reshape((h, w) if gray else (h, w, 3)) if raw else None

    def matte(idx):
        a = None
        if os.path.exists('out/varuna_alpha_720.mp4'):
            a = grab('out/varuna_alpha_720.mp4', idx, gray=True)
            if a is not None and a.max() == 0: a = None
        if a is not None: return a.astype(np.float32) / 255
        sys.path.insert(0, RVM + '/code')
        import torch
        from model import MattingNetwork
        m = MattingNetwork('mobilenetv3').eval(); m.load_state_dict(torch.load(RVM + '/rvm_mobilenetv3.pth', map_location='cpu'))
        im = grab('public/varuna/footage_1080.mp4', idx, 720, 1280)
        x = torch.from_numpy(im.copy()).permute(2, 0, 1)[None].float() / 255
        rec = [None] * 4
        with torch.no_grad():
            for _ in range(8):
                _, pha, *rec = m(x, *rec, downsample_ratio=0.4)
        return cv2.resize(pha[0, 0].numpy(), (W, H), interpolation=cv2.INTER_LINEAR)

    foot = grab('public/varuna/footage_1080.mp4', fi).astype(np.float32) / 255
    alpha = matte(fi)
    base = cv2.warpAffine(foot, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    ev = plan['ev']
    BA = (28.7, 31.82 + 0.3)
    if BA[0] <= t <= BA[1]:
        k = min(1.0, (t - BA[0]) / 0.3) * (1 - min(1.0, max(0.0, (t - 31.82) / 0.28)))
        bl = cv2.GaussianBlur(base, (0, 0), 28)
        base = base * (1 - k) + bl * k

    bh = layer('behind')
    base = base * m + over(base, bh) * (1 - m)
    BH = (ev['bhav']['a'], 15.3)
    if BH[0] <= t <= BH[1] + 0.3:
        k = min(1.0, (t - BH[0]) / 0.2) * (1 - min(1.0, max(0.0, (t - BH[1]) / 0.3)))
        mb = (m[..., 0] > 0.5).astype(np.uint8)
        ring = cv2.dilate(mb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))).astype(np.float32)
        ring = cv2.GaussianBlur(ring, (0, 0), 1.2)[..., None]
        o = np.clip(ring - m, 0, 1) * k
        base = base * (1 - o) + o
    base = over(base, layer('front'))
    base = over(base, layer('top'))
    img = (np.clip(base, 0, 1) * 255).astype(np.uint8)
    if scale != 1: img = cv2.resize(img, (int(W * scale), int(H * scale)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{OUT}/v{f:05d}.png', img[..., ::-1])
    print('wrote', f)
