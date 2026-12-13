"""HDR (HLG / BT.2020, 10-bit HEVC) export of the Priya case-study reel, v2 (PriyaV2 layers).

Her original HLG footage is rebuilt with the pause trimming of prep_priya.py, the hard-cut punch-ins of
src/priya/v2plan.json (about 540, 900), the blur behind the before/after and message wall, and the testimonial
gap. Her matte (out/priya_alpha_720.mp4, same frame order as the footage) keeps the "behind" layer (subtitle
labels, COACH) behind her and draws the white outline round Bhavika. Layers from PriyaV2 `layer`:
  behind - side subtitles + COACH, behind her     front - hook, photos, stickers, inserts     top - small subs, end card
Usage: python3 scripts/priya_hdr2.py <layer_dir> <audio.wav> <out.mp4> [<base.mp4> <a-b,c-d>]
With a base video and frame ranges (splice fix): only those frames are recomposited, from layers named
<layer>_<a>.webm rendered with --frames=a-b; every other frame is taken from the base video.
"""
import glob, json, os, subprocess, sys
import numpy as np, cv2

LD, audio_p, out_p = sys.argv[1], sys.argv[2], sys.argv[3]
BASE = sys.argv[4] if len(sys.argv) > 5 else None
RANGES = [tuple(map(int, r.split('-'))) for r in sys.argv[5].split(',')] if BASE else []
W, H, FPS = 1080, 1920, 30
N = 2615
S0, G = 53.62, 11.2
O = lambda t: t if t < S0 else t + G
# --- easing (CSS cubic-bezier, as in src/theme.ts) -------------------------------------------------
def bezier(x1, y1, x2, y2):
    def f(x):
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(40):
            m = (lo + hi) / 2
            bx = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3
            if bx < x: lo = m
            else: hi = m
        m = (lo + hi) / 2
        return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3
    return f
EASE_OUT = bezier(0.16, 1, 0.3, 1)
EASE_IN = bezier(0.5, 0, 0.75, 0)
def tween(t, start, dur, e=EASE_OUT): return e(min(1.0, max(0.0, (t - start) / dur)))
def win(t, a, b, fi=0.3, fo=0.25):
    return 0.0 if (t < a or t > b + fo) else min(tween(t, a, fi, EASE_OUT), 1 - tween(t, b, fo, EASE_IN))

# --- camera: hard-cut punch-ins -----------------------------------------------------------------
PLAN = json.load(open('src/priya/v2plan.json'))['zoom']
def M(t):
    s = next((z['s'] for z in PLAN if z['a'] <= t < z['b']), 1.0)
    return np.float32([[s, 0, (1 - s) * 540], [0, s, (1 - s) * 900]])
BA = (O(56.0), O(61.0))
WALL = (O(61.0), O(68.2))
BHAV = (27.21, 29.6)
# front-layer brightness lift: full-screen B-roll (gym, testimonial) a lot, photo cards a little
BROLL = [(O(37.91) - 0.05, O(41.6) + 0.3, 1.9, 2.15), (S0 - 0.05, S0 + G + 0.05, 1.9, 2.15),
         (0, 3.15, 1.7, 2.4), (10.4, 19.2, 1.3, 2.3), (18.7, 21.7, 1.3, 2.3),
         (27.1, 30.0, 2.2, 2.4),  # Bhavika name card: lifted like the subtitle labels
         (O(56.0) - 0.1, O(61.0) + 0.45, 1.9, 2.2),  # before/after photos and numbers: as bright as the gym clip
         (O(61.0) - 0.1, O(68.2) + 0.35, 1.9, 2.2)]  # message wall

# --- readers -------------------------------------------------------------------------------------
def reader(args, shape, dtype):
    p = subprocess.Popen(['ffmpeg', '-v', 'error'] + args + ['-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    n = int(np.prod(shape)) * np.dtype(dtype).itemsize
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        yield np.frombuffer(b, dtype).reshape(shape)

def intervals():
    """Same keep-intervals as scripts/prep_priya.py."""
    clips = sorted(glob.glob('footage/batch6/raw/IMG_41*.MOV'))
    out = []
    for ci, f in enumerate(clips):
        w = [x for s in json.load(open(f[:-4] + '.json')) for x in s['words']]
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
        tail = 0.7 if ci == len(clips) - 1 else 0.22
        a = max(0.0, w[0]['s'] - 0.08)
        for i in range(len(w) - 1):
            if w[i + 1]['s'] - w[i]['e'] > 0.35:
                out.append((f, a, w[i]['e'] + 0.1)); a = w[i + 1]['s'] - 0.1
        out.append((f, a, min(dur, w[-1]['e'] + tail)))
    return out

def footage_frames():
    """Her original HLG footage (BT.2020, HLG signal) as float32 RGB 1080x1920, with the pauses cut."""
    for f, a, b in intervals():
        for fr in reader(['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', f,
                          '-vf', 'fps=30,scale=1080:1920:in_color_matrix=bt2020:in_range=tv:flags=lanczos,format=rgb48le', '-pix_fmt', 'rgb48le'], (H, W, 3), np.uint16):
            yield fr.astype(np.float32) / 65535.0

def layer_frames(path, start_frame=0):
    for _ in range(start_frame):
        yield None
    for fr in reader(['-c:v', 'libvpx-vp9', '-i', path, '-pix_fmt', 'rgba'], (H, W, 4), np.uint8):
        yield fr
    while True:
        yield None

# --- SDR -> HLG ----------------------------------------------------------------------------------
M709_2020 = np.float32([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]])
A_, B_, C_ = 0.17883277, 0.28466892, 0.55991073
def hlg_oetf(e):
    e = np.clip(e, 0, 1)
    return np.where(e <= 1 / 12, np.sqrt(3 * e), A_ * np.log(np.maximum(12 * e - B_, 1e-6)) + C_)
REF = 0.2650
def sdr_to_hlg(rgb8, boost=1.0, gamma=2.4):
    lin = (rgb8.astype(np.float32) / 255.0) ** gamma
    return hlg_oetf((lin @ M709_2020.T) * REF * boost).astype(np.float32)

def hlg_inv(e):
    return np.where(e <= 0.5, e * e / 3, (np.exp((e - C_) / A_) + B_) / 12)
GRADE = 2 ** float(os.environ.get('GRADE_STOPS', '0'))  # the brightness option picked for the reel (option 2: 0.33)
GRADE = None if GRADE == 1 else np.float32(GRADE)
GRADE2 = (np.float32(2 ** float(os.environ['GRADE2_STOPS'])), np.float32(os.environ.get('GRADE2_SAT', '1'))) if os.environ.get('GRADE2_STOPS') else None

def over(base, rgba, boost=None):
    if rgba is None: return base
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    if a.max() == 0: return base
    col = sdr_to_hlg(rgba[..., :3], boost[0], boost[1]) if boost else sdr_to_hlg(rgba[..., :3])
    return col * a + base * (1 - a)

def screen(base, rgba):
    if rgba is None: return base
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    if a.max() == 0: return base
    col = sdr_to_hlg(rgba[..., :3]) * a
    return 1 - (1 - base) * (1 - col)

def blur(img, sigma):
    return cv2.GaussianBlur(img, (0, 0), sigma, borderType=cv2.BORDER_REPLICATE) if sigma > 0.3 else img

def matte_frames():
    for fr in reader(['-i', 'out/priya_alpha_720.mp4', '-pix_fmt', 'gray'], (1280, 720), np.uint8):
        yield cv2.resize(fr, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0

# --- composite -----------------------------------------------------------------------------------
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', audio_p, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k', '-shortest',
                        '-vf', 'scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '16', '-tag:v', 'hvc1',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        *(['-ss', f"{int(os.environ['TRIM']) / FPS:.4f}"] if os.environ.get('TRIM') else []),
                        '-movflags', '+faststart', out_p], stdin=subprocess.PIPE)
foot, matte = footage_frames(), matte_frames()
if BASE:
    base_v = reader(['-i', BASE, '-vf', 'scale=in_color_matrix=bt2020:in_range=tv:flags=lanczos,format=rgb48le', '-pix_fmt', 'rgb48le'], (H, W, 3), np.uint16)
    def ranged(name):
        its = {a: layer_frames(f'{LD}/{name}_{a}.webm') for a, b in RANGES}
        for f in range(N):
            r = next((a for a, b in RANGES if a <= f <= b), None)
            yield next(its[r]) if r is not None else None
    behind, front, top = ranged('behind'), ranged('front'), ranged('top')
else:
    behind, front, top = layer_frames(f'{LD}/behind.webm'), layer_frames(f'{LD}/front.webm'), layer_frames(f'{LD}/top.webm')
# subtitle labels, outline and end card are lifted to sit level with her (bright) wall, not grey against it
LIFT = (2.2, 2.4)
WHITE = float(sdr_to_hlg(np.full((1, 1, 3), 255, np.uint8), *LIFT)[0, 0, 0])
RING = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))
GAP0, GAP1 = round(S0 * FPS), round((S0 + G) * FPS)
last = lastm = None; used = 0
for f in range(N):
    t = f / FPS
    if f < GAP0 or f >= GAP1:
        nxt = next(foot, None)
        if nxt is not None:
            last = nxt; used += 1
            lastm = next(matte, lastm)
    if BASE:
        # BASE_TRIM: the base was already trimmed by this many frames; the trimmed-off head is cut again anyway
        bf = np.zeros((H, W, 3), np.uint16) if f < int(os.environ.get('BASE_TRIM', 0)) else next(base_v, bf if f else None)  # base may end a frame early
        if not any(a <= f <= b for a, b in RANGES):
            next(behind); next(front); next(top)
            enc.stdin.write(bf.astype('<u2').tobytes())
            continue
    Mt = M(t)
    base = cv2.warpAffine(last, Mt, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpAffine(lastm, Mt, (W, H), flags=cv2.INTER_LINEAR)
    ba = win(t, BA[0], BA[1], 0.35, 0.35)
    if ba > 0:
        base = blur(base, ba * 10) * (1 - ba * 0.12)
    if WALL[0] - 0.05 <= t <= WALL[1] + 0.3:
        bg = min(tween(t, WALL[0], 0.3, EASE_OUT), 1 - tween(t, WALL[1], 0.3, EASE_IN))
        if bg > 0: base = base * (1 - bg) + blur(base, 18) * bg
    bh = next(behind)
    if bh is not None:
        mm = m[..., None]
        base = base * mm + over(base.copy(), bh, LIFT) * (1 - mm)
    if BHAV[0] <= t <= BHAV[1] + 0.3:  # white outline round Bhavika
        k = min(1.0, (t - BHAV[0]) / 0.2) * (1 - min(1.0, max(0.0, (t - BHAV[1]) / 0.3)))
        ring = cv2.GaussianBlur(cv2.dilate((m > 0.5).astype(np.uint8), RING).astype(np.float32), (0, 0), 1.2)
        o = (np.clip(ring - m, 0, 1) * k)[..., None]
        base = base * (1 - o) + WHITE * o
    bo = next(((g, gm) for a, b, g, gm in BROLL if a <= t <= b), None)
    base = over(base, next(front), bo)
    base = over(base, next(top), LIFT)
    if GRADE: base = hlg_oetf(hlg_inv(np.clip(base, 0, 1)) * GRADE)
    if GRADE2:  # a second pass on top (colour option 7 on the case study: +0.3 stop, saturation x1.15), as scripts/hdr_grade.py
        L = hlg_inv(np.clip(base, 0, 1)) * GRADE2[0]
        Y = (L * np.float32([0.2627, 0.678, 0.0593])).sum(-1, keepdims=True)
        base = hlg_oetf(np.maximum(Y + (L - Y) * GRADE2[1], 0))
    enc.stdin.write((np.clip(base, 0, 1) * 65535).astype('<u2').tobytes())
    if f % 200 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait()
print('done', N, 'footage frames used', used)
