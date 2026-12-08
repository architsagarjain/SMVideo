"""HDR (HLG / BT.2020, 10-bit HEVC) export of the Priya case-study reel.

Her iPhone footage stays HDR: it is rebuilt from the original MOVs with the same pause trimming as
prep_priya.py, the reel's section push-ins, the blur behind the before/after and the message wall, and
the testimonial gap. The Remotion graphics are rendered as transparent layers (PriyaReel prop `layer`):
  front   - everything except her footage, subtitles and flares
  subs    - subtitles only (kept at reference white)
  flare   - the light-flare transitions (screen blend)
  behind  - COACH behind her (from start frame given)
  subject - her cut-out for the ending; its alpha is the matte that keeps her in front of COACH
SDR graphics are converted to HLG at reference white (75 % HLG, BT.2408). Full-screen SDR B-roll
(Qatar photo, gym clip, testimonial) is lifted so it sits closer to her HDR footage.

Usage: python3 scripts/priya_hdr.py <layer_dir> <behind_first_frame> <audio.wav> <out.mp4>
"""
import glob, json, subprocess, sys
import numpy as np, cv2

LD, B0, audio_p, out_p = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
W, H, FPS = 1080, 1920, 30
N = 2561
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

# --- camera: section push-ins (src/priya/Reel.tsx zoomAt), about (540, 1000) ---------------------
SECTIONS = [0, 27.2, 41.77, 53.84, 68.31, 99]
def zoom(src):
    i = 0
    while i < len(SECTIONS) - 1 and src >= SECTIONS[i + 1]: i += 1
    a, b = SECTIONS[i], min(SECTIONS[i + 1], 74.2)
    return 1.0 + 0.07 * min(1.0, max(0.0, (src - a) / (b - a)))
def M(t):
    src = t if t < S0 else (t - G if t >= S0 + G else S0)
    s = zoom(src)
    return np.float32([[s, 0, (1 - s) * 540], [0, s, (1 - s) * 1000]])
BA = (O(56.0), O(61.0))
WALL = (O(61.0), O(68.2))
BROLL = [(O(1.0) - 0.05, O(3.0) + 0.3), (O(37.91) - 0.05, O(41.6) + 0.3), (S0 - 0.05, S0 + G + 0.05)]
BOOST, BGAMMA = 1.9, 2.15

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

def over(base, rgba, boost=False):
    if rgba is None: return base
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    if a.max() == 0: return base
    col = sdr_to_hlg(rgba[..., :3], BOOST, BGAMMA) if boost else sdr_to_hlg(rgba[..., :3])
    return col * a + base * (1 - a)

def screen(base, rgba):
    if rgba is None: return base
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    if a.max() == 0: return base
    col = sdr_to_hlg(rgba[..., :3]) * a
    return 1 - (1 - base) * (1 - col)

def blur(img, sigma):
    return cv2.GaussianBlur(img, (0, 0), sigma, borderType=cv2.BORDER_REPLICATE) if sigma > 0.3 else img

# --- composite -----------------------------------------------------------------------------------
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', audio_p, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k', '-shortest',
                        '-vf', 'scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '16', '-tag:v', 'hvc1',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-movflags', '+faststart', out_p], stdin=subprocess.PIPE)
foot = footage_frames()
front, subs, flare = layer_frames(f'{LD}/front.webm'), layer_frames(f'{LD}/subs.webm'), layer_frames(f'{LD}/flare.webm')
behind, subject = layer_frames(f'{LD}/behind.webm', B0), layer_frames(f'{LD}/subject.webm', B0)
GAP0, GAP1 = round(S0 * FPS), round((S0 + G) * FPS)  # Remotion Sequences: footage frames [0, GAP0) then from GAP1
last, used = None, 0
for f in range(N):
    t = f / FPS
    if f < GAP0 or f >= GAP1:
        nxt = next(foot, None)
        if nxt is not None: last = nxt; used += 1
    base = cv2.warpAffine(last, M(t), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ba = win(t, BA[0], BA[1], 0.35, 0.35)
    if ba > 0:
        base = blur(base, ba * 10) * (1 - ba * 0.35)
    if WALL[0] - 0.05 <= t <= WALL[1] + 0.3:
        bg = min(tween(t, WALL[0], 0.3, EASE_OUT), 1 - tween(t, WALL[1], 0.3, EASE_IN))
        if bg > 0: base = base * (1 - bg) + blur(base, 18) * bg
    bh, sj = next(behind), next(subject)
    if bh is not None:
        m = sj[..., 3:4].astype(np.float32) / 255.0 if sj is not None else 0.0
        base = base * m + over(base.copy(), bh) * (1 - m)
    base = over(base, next(front), any(a <= t <= b for a, b in BROLL))
    base = over(base, next(subs))
    base = screen(base, next(flare))
    enc.stdin.write((np.clip(base, 0, 1) * 65535).astype('<u2').tobytes())
    if f % 200 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait()
print('done', N, 'footage frames used', used)
