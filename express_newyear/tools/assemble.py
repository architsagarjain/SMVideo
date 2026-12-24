"""python tools/assemble.py FR OUT.mp4 [--audio output/music.wav] [--range A B] [--stills DIR F1 F2 ...] [--allow-missing] [--jobs N]
Composites the rendered shots (FR/c, FR/n, FR/d, FR/plate.png) into the 450 frame, 30 fps, 1080x1350 film.
--range is inclusive. --stills writes DIR/F0020.png ... and no film."""
import argparse, os, subprocess, sys, time
from functools import lru_cache
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import moon
from shots import E_CAM, crane_quad
ASSETS = os.path.join(os.path.dirname(HERE), 'assets')
W, H, FPS, N = 1080, 1350, 30, 450
START = dict(c=0, n=70, d=236); LAST = dict(c=69, n=165, d=213)
FR = None; ALLOW = False; HAVE = {}

def smooth(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def out(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3

# ---- which source frames a film frame needs
def parts(F):
    """[(shot, shot frame, weight)]"""
    if 231 <= F <= 240:
        w = smooth((F - 230) / 11)
        return [('n', min(F - 70, 165), 1 - w), ('d', max(F - 236, 0), w)]
    s = 'c' if F < 70 else 'n' if F < 236 else 'd'
    return [(s, F - START[s], 1.)]

def scan():
    for s in 'cnd':
        p = os.path.join(FR, s); HAVE[s] = sorted(int(f[:-4]) for f in (os.listdir(p) if os.path.isdir(p) else []) if f.endswith('.png') and f[:-4].isdigit())

def runs(v):
    r = []
    for x in v:
        if r and x == r[-1][1] + 1: r[-1][1] = x
        else: r.append([x, x])
    return ', '.join(f'{a:04d}' if a == b else f'{a:04d}-{b:04d}' for a, b in r)

def check(frames):
    need = {s: sorted({f for F in frames for t, f, _ in parts(F) if t == s}) for s in 'cnd'}; bad = []
    for s in 'cnd':
        have = set(HAVE[s]); m = [f for f in need[s] if f not in have]
        if m: bad.append(f'  {s}/ ({len(m)} of {len(need[s])}): {runs(m)}')
        if need[s] and not have and ALLOW: sys.exit(f'no frames at all in {FR}/{s}')
    if need['d'] and not os.path.exists(f'{FR}/plate.png'): bad.append('  plate.png')
    if bad: print('missing in ' + FR + ':\n' + '\n'.join(bad), file=sys.stderr)
    if bad and not ALLOW: sys.exit('stopped (use --allow-missing to fill with the nearest frame)')

# ---- loading: float32 RGB(A) 0..1, colour premultiplied before any resampling so edges stay clean
def grow(a):
    if a.shape[:2] == (H, W): return a
    up = a.shape[0] < H; src = a; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4 if up else cv2.INTER_AREA)
    if up:                                                      # sharpen, but never past the neighbouring source pixels: no ringing or pale outlines
        a = a + .22 * (a - cv2.GaussianBlur(a, (0, 0), 1.2)); k = np.ones((3, 3), np.uint8)
        lo, hi = (cv2.resize(m(src, k), (W, H), interpolation=cv2.INTER_LINEAR) for m in (cv2.erode, cv2.dilate)); a = np.minimum(np.maximum(a, lo), hi)
    a = np.clip(a, 0, 1)
    if a.shape[2] == 4: a[..., :3] = np.minimum(a[..., :3], a[..., 3:])
    return a

def read(p, alpha):
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if a is None: raise RuntimeError(f'cannot read {p}')
    if '/n/' in p: a = moon.clean(a)
    a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255)
    if a.ndim == 2: a = np.dstack([a] * 3)
    if not alpha: return grow(a[..., 2::-1].copy())
    if a.shape[2] == 3: a = np.dstack([a, np.ones(a.shape[:2], np.float32)])
    a = a[..., [2, 1, 0, 3]]; a[..., :3] *= a[..., 3:]; return grow(a)

@lru_cache(2)
def frame(s, f):
    h = HAVE[s]
    if f not in h: e = [x for x in h if x <= f]; f = e[-1] if e else h[0]
    return read(f'{FR}/{s}/{f:04d}.png', s == 'd')

# ---- layers made once per process: (x, y, premultiplied RGBA)
def crop(a, pad=2):
    ys, xs = np.where(a[..., 3] > .5 / 255); y0, y1, x0, x1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, H), max(xs.min() - pad, 0), min(xs.max() + pad + 1, W)
    return int(x0), int(y0), a[y0:y1, x0:x1].copy()

@lru_cache(None)
def words(y, t):
    """same lettering and shadow as overlay.text()"""
    f = ImageFont.truetype(f'{ASSETS}/outfit-800.ttf', 106); s = Image.new('RGBA', (W, H), 0); ImageDraw.Draw(s).text((64, y + 4), t, font=f, fill=(6, 12, 60, 110), anchor='ls')
    s = np.asarray(s.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255; s = np.dstack([s[..., :3] * s[..., 3:], s[..., 3]])
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((64, y), t, font=f, fill=255, anchor='ls'); m = np.asarray(m).astype(np.float32)[..., None] / 255
    return crop(s * (1 - m) + m)

@lru_cache(None)
def logo():
    L = Image.open(f'{ASSETS}/express-cranes-logo.png').convert('RGBA'); w = 620; L = L.resize((w, round(w * L.height / L.width)), Image.LANCZOS)
    a = np.asarray(L).astype(np.float32) / 255; a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); return (W - w) // 2, 1262 - L.height // 2, np.pad(a, ((2, 2), (2, 2), (0, 0)))

@lru_cache(None)
def crane():
    """overlay.lay(): shadow and crane warped to the ground card, cropped to one box"""
    q = np.float32(crane_quad(E_CAM)); L = []
    for n in ('x900_shadow', 'x900'):
        c = cv2.cvtColor(cv2.imread(f'{ASSETS}/{n}.png', -1), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255; h, w = c.shape[:2]; c[..., :3] *= c[..., 3:]
        k = np.linalg.norm(q[1] - q[0]) / w; c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = c.shape[:2]
        c = np.clip(cv2.warpPerspective(c, cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q), (W, H), flags=cv2.INTER_CUBIC), 0, 1)
        if n == 'x900': c[..., :3] *= np.float32([1, .985, .95])
        L.append(c)
    x, y, _ = crop(np.maximum(*L)); _, _, b = crop(np.maximum(*L)); h, w = b.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = xx * .88 + yy * .47
    return x, y, L[0][y:y + h, x:x + w].copy(), L[1][y:y + h, x:x + w].copy(), d, float(d.max())

def over(im, x, y, L, k=1., dy=0.):
    if k <= 0: return
    if dy:
        n = int(np.ceil(dy)); L = cv2.warpAffine(L, np.float32([[1, 0, 0], [0, 1, dy]]), (L.shape[1], L.shape[0] + n), flags=cv2.INTER_LINEAR)
    b = im[y:y + L.shape[0], x:x + L.shape[1]]; L = L[:b.shape[0], :b.shape[1]]; b *= 1 - k * L[..., 3:]; b += k * L[..., :3]

# ---- the shots
def night(f):
    im = frame('n', f).copy(); gone = 1 - smooth((f - 150) / 10)
    for y, t, a in ((136, 'May your year', 90), (244, 'take flight', 100)):
        u = (f - a) / 16
        if u > 0 and gone > 0: x0, y0, L = words(y, t); over(im, x0, y0, L, smooth(u) * gone, 18 * (1 - out(u)))
    return im

@lru_cache(1)
def plate():
    p = f'{FR}/plate.png'; return read(p, False) if os.path.exists(p) else np.full((H, W, 3), np.float32([.98, .78, .62]), np.float32)

def dawn(f):
    g = frame('d', f); im = plate() * (1 - g[..., 3:]) + g[..., :3]
    k = smooth((f - 81) / 5)                                    # the printed crane becomes the real one
    if k > 0:
        x, y, sh, c, d, dm = crane(); over(im, x, y, sh, k)
        gain = .12 * smooth((f - 82) / 6) * (1 - smooth((f - 88) / 12)); s = (f - 84) / 26
        if gain > 0 or 0 < s < 1:
            if 0 < s < 1: S = 75.; p = -2.5 * S + s * (dm + 5 * S); gain = gain + .18 * np.exp(-((d - p) / S) ** 2)[..., None]
            c = np.dstack([np.minimum(c[..., :3] * (1 + gain), c[..., 3:]), c[..., 3]])
        over(im, x, y, c, k)
    u = (f - 160) / 18
    if u > 0: x, y, L = logo(); over(im, x - 2, y - 2, L, smooth(u), 16 * (1 - out(u)))
    return im

def film(F):
    im = 0
    for s, f, w in parts(F):
        a = frame('c', f) if s == 'c' else night(f) if s == 'n' else dawn(f); im = a * w if w < 1 else a
        if w < 1: tot = im if s == 'n' else tot + im; im = tot
    g = np.random.default_rng(9000 + F).standard_normal((H, W, 1), np.float32) * 1.2
    return np.clip(im * 255 + g + .5, 0, 255).astype(np.uint8)

def setup(fr, allow, have): global FR, ALLOW; FR, ALLOW = fr, allow; HAVE.update(have); cv2.setNumThreads(1)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = ap.add_argument
    A('fr'); A('out', nargs='?'); A('--audio'); A('--range', nargs=2, type=int, metavar=('A', 'B'), default=(0, N - 1)); A('--stills', nargs='+', metavar=('DIR', 'F')); A('--allow-missing', action='store_true'); A('--jobs', type=int, default=1); A('--x264-threads', type=int, default=0)
    o = ap.parse_args(); jobs = max(1, min(4, o.jobs)); setup(o.fr.rstrip('/'), o.allow_missing, {}); scan()
    a, b = o.range; frames = [int(x) for x in o.stills[1:]] if o.stills else list(range(a, b + 1))
    if not frames or min(frames) < 0 or max(frames) >= N: ap.error(f'film frames are 0..{N - 1}')
    if not o.stills and not o.out: ap.error('OUT.mp4 is needed')
    if o.audio and not os.path.exists(o.audio): ap.error(f'no audio file {o.audio}')
    check(frames); t0 = time.time(); pool = Pool(jobs, setup, (FR, ALLOW, HAVE)) if jobs > 1 else None; it = pool.imap(film, frames, 2) if pool else map(film, frames)
    if o.stills:
        os.makedirs(o.stills[0], exist_ok=True)
        for F, im in zip(frames, it): cv2.imwrite(f'{o.stills[0]}/F{F:04d}.png', im[..., ::-1])
    else:
        dur = len(frames) / FPS; cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
        if o.audio: cmd += ['-ss', f'{a / FPS:.6f}', '-i', o.audio, '-map', '0:v', '-map', '1:a', '-af', 'apad', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000']
        cmd += ['-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv',
                '-c:v', 'libx264', '-profile:v', 'high', '-crf', '16', '-preset', 'medium', '-threads', str(o.x264_threads), '-r', str(FPS), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-t', f'{dur:.6f}', '-movflags', '+faststart', o.out]
        os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True); p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for im in it: p.stdin.write(im.tobytes())
            p.stdin.close()
        except BrokenPipeError: pass
        if p.wait(): sys.exit('ffmpeg failed')
    if pool: pool.close(); pool.join()
    t = time.time() - t0; print(f'{len(frames)} frames in {t:.1f} s ({t / len(frames) * 1000:.0f} ms each) -> {o.stills[0] if o.stills else o.out}')
if __name__ == '__main__': main()
