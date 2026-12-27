"""HDR export of the landing-page video: her original HLG takes (cut exactly like scripts/prep_landing.py),
hard-cut punch-ins from src/landing/plan.json, then the two Remotion layers on top (gfx lifted to sit level
with her bright wall, media - photos, 3D icons, the testimonial - lifted less).

Usage: python3 scripts/landing_hdr.py <layer_dir with back.webm + gfx.webm + media.webm> <audio.wav> <out.mp4>
The back layer (words behind her head) goes under her RVM matte (MATTE env, default out/landing2/matte.mp4).
Splice: add <base.mp4> <a-b,c-d>; only those frame ranges are recomposited, from <layer_dir>/{gfx,media}_<a>.webm
(rendered with --frames=a-b), every other frame is copied from base.mp4.
"""
import json, os, subprocess, sys
import numpy as np, cv2

LD, audio_p, out_p = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1920, 1080, 30
P = json.load(open('src/landing/plan.json'))
N, S0, G = int(os.environ.get('NFRAMES', P['frames'])), P['S0'], P['G']
GAP0, GAP1 = round(S0 * FPS), round((S0 + G) * FPS)
OX, OY = P['origin']
LIFT, MEDIA = (2.2, 2.4), (1.6, 2.25)


def zoom(t):
    return next((z['s'] for z in P['zoom'] if z['a'] <= t < z['b']), 1.0)


def reader(args, shape, dtype):
    p = subprocess.Popen(['ffmpeg', '-v', 'error'] + args + ['-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    n = int(np.prod(shape)) * np.dtype(dtype).itemsize
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        yield np.frombuffer(b, dtype).reshape(shape)


def footage_frames():
    """Joined HLG footage, frame-exact with the SDR proxy (same -ss / -frames per part)."""
    for k in json.load(open('footage/landing/intervals.json')):
        f = f"footage/landing/raw/{k['clip']}.MOV"
        got = 0
        for fr in reader(['-ss', f"{k['a']:.3f}", '-i', f, '-frames:v', str(k['n']),
                          '-vf', 'fps=30,scale=1920:1080:in_color_matrix=bt2020:in_range=tv:flags=lanczos,format=rgb48le', '-pix_fmt', 'rgb48le'], (H, W, 3), np.uint16):
            got += 1
            yield fr.astype(np.float32) / 65535.0
        last = fr
        for _ in range(k['n'] - got):  # never drift: pad a short part with its last frame
            yield last.astype(np.float32) / 65535.0


MATTE = os.environ.get('MATTE', 'out/landing2/matte.mp4')


def matte_frames():
    for fr in reader(['-i', MATTE, '-pix_fmt', 'gray'], (H, W), np.uint8):
        yield fr
    while True:
        yield None


def layer_frames(path):
    for fr in reader(['-c:v', 'libvpx-vp9', '-i', path, '-pix_fmt', 'rgba'], (H, W, 4), np.uint8):
        yield fr
    while True:
        yield None


M709_2020 = np.float32([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]])
A_, B_, C_ = 0.17883277, 0.28466892, 0.55991073
REF = 0.2650


def hlg_oetf(e):
    e = np.clip(e, 0, 1)
    return np.where(e <= 1 / 12, np.sqrt(3 * e), A_ * np.log(np.maximum(12 * e - B_, 1e-6)) + C_)


def hlg_inv(e):
    return np.where(e <= 0.5, e * e / 3, (np.exp((e - C_) / A_) + B_) / 12)


# colour grade on her footage only (graphics, photos and clips on top are left as they are):
# GRADE_STOPS brighter, GRADE_SAT colour, BG_DARK stops darker behind her (through her RVM matte, edge pulled in)
GRADE = (np.float32(2 ** float(os.environ.get('GRADE_STOPS', '0'))), np.float32(os.environ.get('GRADE_SAT', '1')))
BG_DARK = np.float32(2 ** -float(os.environ['BG_DARK'])) if os.environ.get('BG_DARK') else None
WARM = float(os.environ.get('GRADE_WARM', '0'))   # + warmer (amber), - cooler (blue)
GRADING = bool(os.environ.get('GRADE_STOPS') or BG_DARK is not None or WARM)
LUMA = np.float32([0.2627, 0.678, 0.0593])
K9 = np.ones((9, 9), np.uint8)


def grade(fr, m=None):
    if not GRADING: return fr
    L = hlg_inv(np.clip(fr, 0, 1)) * GRADE[0]
    if WARM: L = L * np.float32([1 + WARM, 1, 1 - WARM])
    if GRADE[1] != 1:
        Y = (L * LUMA).sum(-1, keepdims=True)
        L = np.maximum(Y + (L - Y) * GRADE[1], 0)
    if BG_DARK is not None and m is not None:
        mm = cv2.GaussianBlur(cv2.erode(m, K9).astype(np.float32) / 255.0, (0, 0), 3)[..., None]
        L = L * (BG_DARK + (1 - BG_DARK) * mm)
    return hlg_oetf(L).astype(np.float32)


def sdr_to_hlg(rgb8, boost, gamma):
    lin = (rgb8.astype(np.float32) / 255.0) ** gamma
    return hlg_oetf((lin @ M709_2020.T) * REF * boost).astype(np.float32)


def over(base, rgba, boost):
    if rgba is None: return base
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    if a.max() == 0: return base
    ys, xs = np.where(a[..., 0] > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1  # only convert the covered box
    out = base.copy()
    aa = a[y0:y1, x0:x1]
    out[y0:y1, x0:x1] = sdr_to_hlg(rgba[y0:y1, x0:x1, :3], *boost) * aa + base[y0:y1, x0:x1] * (1 - aa)
    return out


enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', audio_p, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k', '-shortest',
                        '-vf', 'scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '16', '-tag:v', 'hvc1',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-movflags', '+faststart', out_p], stdin=subprocess.PIPE)
foot = footage_frames()
BASE = sys.argv[4] if len(sys.argv) > 5 else None
RANGES = [tuple(map(int, r.split('-'))) for r in sys.argv[5].split(',')] if BASE else []
if BASE:
    base_in = reader(['-i', BASE, '-vf', 'scale=in_color_matrix=bt2020:in_range=tv,format=rgb48le', '-pix_fmt', 'rgb48le'], (H, W, 3), np.uint16)
else:
    gfx, media = layer_frames(f'{LD}/gfx.webm'), layer_frames(f'{LD}/media.webm')
    back = layer_frames(f'{LD}/back.webm')
# full layers + newer frame ranges on top: OVR_DIR holds {back,gfx,media}_<a>.webm for each a-b in OVR_RANGES
OVR_DIR = os.environ.get('OVR_DIR')
OVR = [tuple(map(int, r.split('-'))) for r in os.environ.get('OVR_RANGES', '').split(',') if r] if OVR_DIR and not BASE else []
full_layers = (back, gfx, media) if OVR else None
mat = matte_frames()
last, lastm = None, None
for f in range(N):
    if BASE:
        bf = next(base_in, None)  # base may be shorter than N: frames past its end must be in a range
        r = next((r for r in RANGES if r[0] <= f <= r[1]), None)
        if r and f == r[0]:
            gfx, media = layer_frames(f'{LD}/gfx_{r[0]}.webm'), layer_frames(f'{LD}/media_{r[0]}.webm')
            back = layer_frames(f'{LD}/back_{r[0]}.webm')
    if BASE and r is None:
        if f < GAP0 or f >= GAP1:
            nxt = next(foot, None)
            if nxt is not None: last = nxt
            nm = next(mat)
            if nm is not None: lastm = nm
        enc.stdin.write(bf.tobytes())
        if f % 300 == 0: print('frame', f, flush=True)
        continue
    if OVR:
        fb, fg, fm = (next(x) for x in full_layers)   # keep the full layers in step
        o = next((r for r in OVR if r[0] <= f <= r[1]), None)
        if o and f == o[0]:
            ob, og, om = (layer_frames(f'{OVR_DIR}/{n}_{o[0]}.webm') for n in ('back', 'gfx', 'media'))
        lay = (next(ob), next(og), next(om)) if o else (fb, fg, fm)
        back, gfx, media = (iter([x]) for x in lay)
    t = f / FPS
    if f < GAP0 or f >= GAP1:
        nxt = next(foot, None)
        if nxt is not None: last = nxt
        nm = next(mat)
        if nm is not None: lastm = nm
    s = zoom(t)
    A = np.float32([[s, 0, (1 - s) * OX], [0, s, (1 - s) * OY]])
    cur = grade(last, lastm)
    base = cur if s == 1.0 else cv2.warpAffine(cur, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    bk = next(back)
    if bk is not None and bk[..., 3].max() > 0 and lastm is not None and not (GAP0 <= f < GAP1):
        m = lastm if s == 1.0 else cv2.warpAffine(lastm, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = (m.astype(np.float32) / 255.0)[..., None]
        base = base * m + over(base, bk, LIFT) * (1 - m)
    base = over(base, next(gfx), LIFT)
    base = over(base, next(media), MEDIA)
    enc.stdin.write((np.clip(base, 0, 1) * 65535).astype('<u2').tobytes())
    if f % 300 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait()
print('done', N)
