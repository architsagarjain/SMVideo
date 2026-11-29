"""HDR (HLG / BT.2020, 10-bit HEVC) export of the 9:16 dahi reel.

Her iPhone footage stays HDR the whole way: it is rebuilt here from the original MOVs with the
reel's framing (wide crop + soft wall fill above her), the reel's camera moves (punch-ins about
her face, the 150 px slide down during the ratings) and the end cut-out, and the Remotion
graphics (rendered as transparent layers with props {"layer": "front" | "behind"}) are converted
from SDR to HLG at reference white (75 % HLG, BT.2408) and laid on top.

Usage: python3 scripts/dahi_hdr.py <front.webm> <behind.webm> <behind_first_frame> <mask.png> <audio_src.mp4> <out.mp4>
"""
import json, subprocess, sys
import numpy as np, cv2

front_p, behind_p, behind_f0, mask_p, audio_p, out_p = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
W, H, FPS = 1080, 1920, 30

# --- easing (CSS cubic-bezier) -------------------------------------------------------------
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
EASE_IN_OUT = bezier(0.65, 0, 0.35, 1)
def tween(t, start, dur, e): return e(min(1.0, max(0.0, (t - start) / dur)))

# camera moves from src/dahi/config.ts: punch(at, end, scale) about FACE (540, 820)
MOVES = [(0.0, 2.6, 1.03), (3.02, 4.05, 1.05), (29.035, 31.7, 1.03)]
def cam(t):
    for at, end, sc in MOVES:
        o0, od = end - 0.12, 0.12
        if t < at or t > o0 + od: continue
        inP, outP = tween(t, at, 0.14, EASE_IN_OUT), tween(t, o0, od, EASE_IN_OUT)
        return 1 + (sc - 1) * inP if t < o0 else sc + (1 - sc) * outP
    return 1.0
SHIFT = (4.067, 29.0, 150)  # ShiftWrap: slide her down during the ratings
def shift(t):
    s0, s1, dy = SHIFT
    if t < s0 - 0.01 or t > s1 + 0.4: return 0.0
    return dy * min(tween(t, s0, 0.4, EASE_OUT), 1 - tween(t, s1, 0.4, EASE_OUT))
def M(t):
    s = cam(t)
    return np.float32([[s, 0, (1 - s) * 540], [0, s, (1 - s) * 820 + shift(t)]])

# --- readers ----------------------------------------------------------------------------------
def reader(args, shape, dtype):
    p = subprocess.Popen(['ffmpeg', '-v', 'error'] + args + ['-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    n = int(np.prod(shape)) * np.dtype(dtype).itemsize
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        yield np.frombuffer(b, dtype).reshape(shape)

def footage_frames():
    """Her original HLG footage, segment by segment, as float32 RGB (HLG signal, BT.2020), 1920x1080."""
    segs = json.load(open('footage/new/dahi/segs.json'))
    for i, p in enumerate(segs):
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', f'footage/new/dahi/p{i:02d}.mov'], capture_output=True, text=True).stdout)
        k = 0
        last = None
        for fr in reader(['-ss', f"{p['from']:.3f}", '-t', f"{p['to'] - p['from']:.3f}", '-i', f"footage/batch3/v2/{p['clip']}",
                          '-vf', 'fps=30,scale=in_color_matrix=bt2020:in_range=tv:flags=lanczos,format=rgb48le', '-pix_fmt', 'rgb48le'], (1080, 1920, 3), np.uint16):
            if k >= n: break
            last = fr
            yield fr.astype(np.float32) / 65535.0
            k += 1
        while k < n:  # pad like tpad=stop_mode=clone
            yield last.astype(np.float32) / 65535.0
            k += 1

MASK = cv2.imread(mask_p, cv2.IMREAD_GRAYSCALE).astype(np.float32)[..., None] / 255.0  # 1080x1440, soft top edge
def wide(src):
    """Same layout as the SDR reel: 810x1080 crop scaled to 1080x1440 at y=480, over a blurred wall fill."""
    fg = cv2.resize(src[:, 700:1510], (1080, 1440), interpolation=cv2.INTER_LANCZOS4)
    bg = cv2.resize(src[0:300, 700:1510], (W, H), interpolation=cv2.INTER_LINEAR)
    for _ in range(3):
        bg = cv2.blur(bg, (121, 121), borderType=cv2.BORDER_REPLICATE)
    out = bg
    out[480:] = fg * MASK + bg[480:] * (1 - MASK)
    return out

# --- SDR graphics -> HLG -----------------------------------------------------------------------
M709_2020 = np.float32([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]])
A, B, C = 0.17883277, 0.28466892, 0.55991073
LUT = np.linspace(0, 1, 4096, dtype=np.float32)
def hlg_oetf(e):
    e = np.clip(e, 0, 1)
    return np.where(e <= 1 / 12, np.sqrt(3 * e), A * np.log(np.maximum(12 * e - B, 1e-6)) + C)
REF = 0.2650  # scene light that maps to 75 % HLG (reference white, 203 cd/m2)
def sdr_to_hlg(rgb8, boost=1.0, gamma=2.4):
    lin = (rgb8.astype(np.float32) / 255.0) ** gamma
    lin = lin @ M709_2020.T
    return hlg_oetf(lin * REF * boost).astype(np.float32)

# The dahi clips in the top panel are SDR; lift them so they sit closer to her HDR footage.
PANEL = (4.067, 29.4, 760)
PANEL_BOOST, PANEL_GAMMA = 1.9, 2.15

def layer_frames(path, start_frame):
    """RGBA graphics layer (VP9 with alpha), padded with transparent frames before start_frame."""
    for _ in range(start_frame):
        yield None
    for fr in reader(['-c:v', 'libvpx-vp9', '-i', path, '-pix_fmt', 'rgba'], (H, W, 4), np.uint8):
        yield fr
    while True:
        yield None

def over(base, rgba, t=-1.0):
    if rgba is None: return base
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    if a.max() == 0: return base
    col = sdr_to_hlg(rgba[..., :3])
    if PANEL[0] <= t <= PANEL[1]:
        r = PANEL[2]
        col[:r] = sdr_to_hlg(rgba[:r, :, :3], PANEL_BOOST, PANEL_GAMMA)
    return col * a + base * (1 - a)

def alpha_frames():
    for fr in reader(['-i', 'footage/new/dahi/alpha_720.mp4', '-vf', 'scale=1080:1920:flags=bicubic,format=gray', '-pix_fmt', 'gray'], (H, W), np.uint8):
        a = np.clip((fr.astype(np.float32) - 10) * 1.04, 0, 255) / 255.0
        yield a[..., None]

# --- composite ---------------------------------------------------------------------------------
N = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', audio_p], capture_output=True, text=True).stdout)
SUBJECT_FROM = 31.4
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', audio_p, '-map', '0:v', '-map', '1:a', '-c:a', 'copy',
                        '-vf', 'scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '16', '-tag:v', 'hvc1',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-movflags', '+faststart', out_p], stdin=subprocess.PIPE)
foot, front, behind, alph = footage_frames(), layer_frames(front_p, 0), layer_frames(behind_p, behind_f0), alpha_frames()
for f in range(N):
    t = f / FPS
    m = M(t)
    base = cv2.warpAffine(wide(next(foot)), m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    am = next(alph)
    bh = next(behind)
    if bh is not None and t >= SUBJECT_FROM:
        a = cv2.warpAffine(am, m, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        base = base * a + over(base.copy(), bh) * (1 - a)  # words behind her: she stays in front
    else:
        base = over(base, bh)
    base = over(base, next(front), t)
    enc.stdin.write((np.clip(base, 0, 1) * 65535).astype('<u2').tobytes())
    if f % 100 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait()
print('done', N)
