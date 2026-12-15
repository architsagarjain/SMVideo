"""Shaadi Mangalam - Kundli Match reel ("Kitne gun mile?").
Usage:  python3 kundli.py OUT.mp4 START END          render a time range (video only)
        python3 kundli.py - --stills t1,t2,... DIR   write still frames
Sources (prepared by prep.sh) live in SRC; website screens in assets/screens (captured by capture_site.js)."""
import sys, os, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
SRC = os.environ.get("KM_SRC", "/tmp/claude-0/km/src")
SCR = os.path.join(HERE, "assets", "screens")
TOTAL = 38.5

MAROON = np.array([112, 18, 48]) / 255
DEEP = np.array([46, 6, 22]) / 255
GOLD = (242, 190, 98)
GOLD2 = (255, 222, 150)
CREAM = (255, 246, 236)

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def eout(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def back(x, s=1.7):
    x = min(max(x, 0.0), 1.0); x -= 1; return 1 + x * x * ((s + 1) * x + s)
def ramp(t, a, b): return min(max((t - a) / (b - a), 0.0), 1.0)

# ----------------------------------------------------------------------------------------------- fonts / text
_fc = {}
def font(name, size, wght=None):
    k = (name, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(os.path.join(FONTS, name), size)
        if wght:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        _fc[k] = f
    return _fc[k]

_tc = {}
def text_layer(txt, fname, size, fill=CREAM, track=0, wght=None, shadow=True, grad=None):
    """RGBA float layer (premultiplied-free, 0..1) of a single line of text."""
    k = (txt, fname, size, fill, track, wght, shadow, grad)
    if k in _tc: return _tc[k]
    f = font(fname, size, wght)
    ws = [f.getlength(c) + track for c in txt] if track else None
    tw = int(sum(ws) - track) if track else int(f.getlength(txt))
    asc, desc = f.getmetrics(); pad = 40
    im = Image.new("RGBA", (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c, w_ in zip(txt, ws): d.text((x, pad), c, font=f, fill=fill + (255,)); x += w_
    else:
        d.text((pad, pad), txt, font=f, fill=fill + (255,))
    a = np.asarray(im).astype(np.float32) / 255
    if grad:  # vertical gradient fill
        g0, g1 = np.array(grad[0]) / 255, np.array(grad[1]) / 255
        yy = np.linspace(0, 1, a.shape[0])[:, None, None]
        a[..., :3] = g0 + (g1 - g0) * yy
    if shadow:
        sh = cv2.GaussianBlur(a[..., 3], (0, 0), size * .08 + 2)
        out = np.zeros_like(a); out[..., 3] = np.clip(sh * .75, 0, 1)
        a = over_rgba(out, a)
    _tc[k] = a
    return a

def over_rgba(bot, top):
    at = top[..., 3:4]; ab = bot[..., 3:4]
    ao = at + ab * (1 - at)
    rgb = (top[..., :3] * at + bot[..., :3] * ab * (1 - at)) / np.maximum(ao, 1e-6)
    return np.concatenate([rgb, ao], 2)

def paste(dst, lay, cx, cy, alpha=1.0, scale=1.0, add=False):
    """Composite RGBA float layer centred at (cx, cy)."""
    if alpha <= 0.003: return
    if abs(scale - 1) > 1e-3:
        lay = cv2.resize(lay, (max(1, int(lay.shape[1] * scale)), max(1, int(lay.shape[0] * scale))), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    h, w = lay.shape[:2]; x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2))
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + w, W), min(y0 + h, H)
    if xa >= xb or ya >= yb: return
    l = lay[ya - y0:yb - y0, xa - x0:xb - x0]; a = l[..., 3:4] * alpha
    if add: dst[ya:yb, xa:xb] += l[..., :3] * a
    else: dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + l[..., :3] * a

def rrect(w, h, r, fill, border=None, bw=0):
    s = 2
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), r * s, fill=fill, outline=border, width=bw * s)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255

# ----------------------------------------------------------------------------------------------- video sources
class Clip:
    def __init__(self, path):
        self.path = path; self.cap = None; self.pos = -1; self.last = None
        c = cv2.VideoCapture(path); self.n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.release()
    def get(self, i):
        i = int(min(max(i, 0), self.n - 1))
        if self.cap is None: self.cap = cv2.VideoCapture(self.path)
        if i == self.pos and self.last is not None: return self.last
        if i != self.pos + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = self.cap.read()
        if not ok: return self.last
        self.pos = i; self.last = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        return self.last
    def at(self, s): return self.get(round(s * FPS))

CL = {}
def clip(name):
    if name not in CL: CL[name] = Clip(os.path.join(SRC, name + ".mp4"))
    return CL[name]

def grade(img, warm=0.04, con=1.06, sat=1.05, lift=0.0):
    g = img.mean(2, keepdims=True)
    img = g + (img - g) * sat
    img = (img - .5) * con + .5 + lift
    img = img * np.array([1 + warm, 1 + warm * .3, 1 - warm])
    return np.clip(img, 0, 1)

_vig = None
def vignette(img, k=.55):
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
        _vig = np.clip(1 - (r ** 2.2) * .9, 0, 1)[..., None].astype(np.float32)
    return img * (1 - k + k * _vig)

def zoom(img, s, cx=W / 2, cy=H / 2, rot=0.0):
    if abs(s - 1) < 1e-4 and abs(rot) < 1e-4: return img
    M = cv2.getRotationMatrix2D((cx, cy), rot, s)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def zoom_blur(img, amt, cx=W / 2, cy=H / 2, n=7):
    if amt < .004: return img
    acc = np.zeros_like(img)
    for k in range(n): acc += zoom(img, 1 + amt * k / (n - 1), cx, cy)
    return acc / n

def bottom_shade(img, top=1350, k=.65):
    g = np.clip((np.arange(H) - top) / (H - top), 0, 1) ** 1.3
    return img * (1 - k * g[:, None, None])

def top_shade(img, bot=520, k=.55):
    g = np.clip((bot - np.arange(H)) / bot, 0, 1) ** 1.4
    return img * (1 - k * g[:, None, None])

# ----------------------------------------------------------------------------------------------- gold particles
RNG = np.random.default_rng(7)
PART = RNG.random((140, 5))
def particles(img, t, k=1.0, y0=0, y1=H):
    if k <= 0: return
    for i, (px, py, ps, pv, ph) in enumerate(PART):
        y = y1 - ((py * (y1 - y0) + t * (30 + 90 * pv)) % (y1 - y0))
        x = px * W + 18 * math.sin(t * (.6 + pv) + ph * 6)
        r = 1.2 + ps * 3.2; tw = .5 + .5 * math.sin(t * (2 + 3 * pv) + ph * 9)
        a = k * (.25 + .75 * tw) * (.5 if ps < .6 else 1)
        x0, x1 = int(x - r * 4), int(x + r * 4) + 1; ya, yb = int(y - r * 4), int(y + r * 4) + 1
        if x0 < 0 or ya < 0 or x1 >= W or yb >= H: continue
        yy, xx = np.mgrid[ya:yb, x0:x1]; g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[..., None]
        img[ya:yb, x0:x1] += g * a * np.array([1.0, .82, .5], np.float32)

def flash(img, a, col=(1.0, .9, .7)):
    if a <= 0: return img
    return img * (1 - a) + np.array(col, np.float32) * a

# ----------------------------------------------------------------------------------------------- captions (VO subtitles)
VO_T0 = {"L1": 0.3, "L2": 4.3, "L3": 5.7, "L4": 9.9, "L5": 12.5, "L6": 23.2, "L7": 30.8}
CAPS = [  # (start, end, text, highlight words)
    (0.35, 3.95, "Rishta aaya… aur ghar mein bas ek hi sawaal…", ["sawaal…"]),
    (5.75, 8.25, "Ab pandit ji ke appointment ka intezaar nahi.", ["intezaar", "nahi."]),
    (9.95, 12.35, "Bas dono ki birth details daaliye…", ["birth", "details"]),
    (12.55, 15.4, "…aur Shaadi Mangalam deta hai 36-point Guna Milan", ["Shaadi", "Mangalam", "36-point"]),
    (15.45, 19.5, "turant, aur bilkul FREE.", ["FREE."]),
    (30.85, 34.6, "Aaj hi apni Kundli Match kijiye — Shaadi Mangalam par.", ["Kundli", "Match"]),
]
CAP_DARK = False
def caption_layer(txt, hl, maxw=930):
    f = font("Poppins-SemiBold.ttf", 46); words = txt.split(" ")
    lines, cur = [], []
    for w_ in words:
        if f.getlength(" ".join(cur + [w_])) > maxw and cur: lines.append(cur); cur = []
        cur.append(w_)
    lines.append(cur)
    lh = 64; im = Image.new("RGBA", (W, lh * len(lines) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        tw = f.getlength(" ".join(ln)); x = (W - tw) / 2; y = 30 + li * lh
        for w_ in ln:
            col = ((176, 92, 20) if w_ in hl else (96, 14, 40)) if CAP_DARK else (GOLD2 if w_ in hl else CREAM)
            d.text((x, y), w_, font=f, fill=col + (255,)); x += f.getlength(w_ + " ")
    a = np.asarray(im).astype(np.float32) / 255
    if CAP_DARK: return a
    sh = cv2.GaussianBlur(a[..., 3], (0, 0), 6); out = np.zeros_like(a); out[..., 3] = np.clip(sh * .85, 0, 1)
    return over_rgba(out, a)
_cap = {}
def captions(img, t, cy=1715):
    if t >= 30: cy = 1770
    for s, e, txt, hl in CAPS:
        if s - .2 <= t <= e + .25:
            if (txt, CAP_DARK) not in _cap: _cap[(txt, CAP_DARK)] = caption_layer(txt, hl)
            a = ease(ramp(t, s - .2, s + .12)) * (1 - ease(ramp(t, e, e + .25)))
            paste(img, _cap[(txt, CAP_DARK)], W / 2, cy + 18 * (1 - ease(ramp(t, s - .2, s + .2))), a)

# ----------------------------------------------------------------------------------------------- guna meter
def guna_meter(img, cx, cy, R, lit, t, alpha=1.0, label=True, search=False, glow=1.0, sub="/ 36 GUNA"):
    if alpha <= 0: return
    s = 2; size = int(R * 2.9); im = Image.new("RGBA", (size * s, size * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = size * s / 2; r0, r1 = R * .80 * s, R * s
    for k in range(36):
        a0 = -90 + k * 10 + 1.6; a1 = a0 + 10 - 3.2
        on = k < lit
        if search: on = (math.sin(t * 9 + k * 1.7) + math.sin(t * 5.3 + k * .9)) > .9
        col = (255, 214, 130, 255) if on else (255, 236, 210, 60)
        d.arc((c - r1, c - r1, c + r1, c + r1), a0, a1, fill=col, width=int(r1 - r0))
    if label:
        n = "?" if search else str(int(lit))
        fn = font("PlayfairDisplay-Var.ttf", int(R * .82 * s), 700)
        tw = fn.getlength(n); d.text((c - tw / 2, c - R * .62 * s), n, font=fn, fill=GOLD2 + (255,))
        fs = font("Poppins-SemiBold.ttf", int(R * .17 * s)); lab = sub
        tw = fs.getlength(lab); d.text((c - tw / 2, c + R * .30 * s), lab, font=fs, fill=CREAM + (230,))
    im = im.resize((size, size), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    g = cv2.GaussianBlur(a, (0, 0), R * .08)
    paste(img, g, cx, cy, alpha * .9 * glow, add=True)
    paste(img, a, cx, cy, alpha)

# ----------------------------------------------------------------------------------------------- the phone
META = json.load(open(os.path.join(SCR, "meta.json")))
SCREENS = [m["f"].split("/")[-1].replace(".png", ".jpg") for m in META]
_simg = {}
def screen_state(i):
    if i not in _simg:
        _simg[i] = np.asarray(Image.open(os.path.join(SCR, SCREENS[i])).convert("RGB"))
    return _simg[i]
HEADER = np.asarray(Image.open(os.path.join(SCR, "header.jpg")).convert("RGB")).astype(np.float32) / 255

PW, PH = 600, 1252                 # phone body
SW, SH = 560, 1212                 # screen
PXC = SW / 390                     # screen px per css px
STATUS_CSS, HEAD_CSS = 44, 64
VIEW_CSS = 844 - STATUS_CSS - HEAD_CSS

def status_bar():
    hh = int(STATUS_CSS * PXC); im = Image.new("RGB", (SW, hh), (122, 22, 52)); d = ImageDraw.Draw(im)
    f = font("Poppins-SemiBold.ttf", 25); d.text((58, hh / 2 - 17), "9:41", font=f, fill=(255, 255, 255))
    x = SW - 60; d.rounded_rectangle((x, hh / 2 - 9, x + 38, hh / 2 + 9), 5, outline=(255, 255, 255), width=2)
    d.rectangle((x + 4, hh / 2 - 5, x + 30, hh / 2 + 5), fill=(255, 255, 255))
    for k in range(4): d.rectangle((x - 52 + k * 8, hh / 2 + 6 - k * 4, x - 47 + k * 8, hh / 2 + 9), fill=(255, 255, 255))
    return np.asarray(im).astype(np.float32) / 255
STATUS = status_bar()
HEADER_S = cv2.resize(HEADER, (SW, int(HEAD_CSS * PXC)), interpolation=cv2.INTER_AREA)

def screen_img(state, scroll_css, tap=None, tap_t=0.0):
    s = screen_state(state); sc = 3
    y0 = int(scroll_css * sc); y1 = y0 + int(VIEW_CSS * sc)
    y0 = max(0, min(y0, s.shape[0] - int(VIEW_CSS * sc))); y1 = y0 + int(VIEW_CSS * sc)
    body = cv2.resize(s[y0:y1].astype(np.float32) / 255, (SW, SH - STATUS.shape[0] - HEADER_S.shape[0]), interpolation=cv2.INTER_AREA)
    out = np.concatenate([STATUS, HEADER_S, body], 0)[:SH]
    if out.shape[0] < SH: out = np.concatenate([out, np.ones((SH - out.shape[0], SW, 3), np.float32)], 0)
    if tap is not None and 0 <= tap_t <= .6:           # finger tap ripple (css coords on page)
        tx = tap[0] * PXC; ty = (tap[1] - scroll_css) * PXC + STATUS.shape[0] + HEADER_S.shape[0]
        r = 22 + 60 * eout(tap_t / .6); a = .55 * (1 - tap_t / .6)
        yy, xx = np.mgrid[0:SH, 0:SW]; dd = np.sqrt((xx - tx) ** 2 + (yy - ty) ** 2)
        dot = np.clip(1 - np.abs(dd - r) / 5, 0, 1) * a + np.clip(1 - dd / 26, 0, 1) * .35 * (1 - tap_t / .6)
        out = out * (1 - dot[..., None] * .8) + np.array([.45, .1, .2]) * dot[..., None] * .8
    return out

_body = None
def phone_body():
    global _body
    if _body is None:
        im = Image.new("RGBA", (PW * 2, PH * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, PW * 2 - 1, PH * 2 - 1), 100 * 2, fill=(214, 178, 120, 255))      # gold rim
        d.rounded_rectangle((5, 5, PW * 2 - 6, PH * 2 - 6), 96 * 2, fill=(20, 16, 18, 255))           # black bezel
        _body = np.asarray(im.resize((PW, PH), Image.LANCZOS)).astype(np.float32) / 255
    return _body
_smask = None
def screen_mask():
    global _smask
    if _smask is None: _smask = rrect(SW, SH, 74, (255, 255, 255, 255))[..., 3:4]
    return _smask
_island = None
def island():
    global _island
    if _island is None: _island = rrect(170, 48, 24, (8, 8, 10, 255))
    return _island

def phone_rgba(scr):
    ph = phone_body().copy(); m = screen_mask()
    ox, oy = (PW - SW) // 2, (PH - SH) // 2
    reg = ph[oy:oy + SH, ox:ox + SW]
    reg[..., :3] = reg[..., :3] * (1 - m) + scr * m
    # glass sheen
    yy, xx = np.mgrid[0:SH, 0:SW]; sheen = np.clip(1 - np.abs((xx * .6 + yy * .35) - 380) / 260, 0, 1) * .06
    reg[..., :3] = np.clip(reg[..., :3] + sheen[..., None] * m, 0, 1)
    il = island(); a = il[..., 3:4]
    y_i, x_i = oy + 18, ox + (SW - 170) // 2
    ph[y_i:y_i + 48, x_i:x_i + 170, :3] = ph[y_i:y_i + 48, x_i:x_i + 170, :3] * (1 - a) + il[..., :3] * a
    return ph

def draw_phone(img, scr, cx, cy, scale=1.0, ry=0.0, rx=0.0, rz=0.0, alpha=1.0, glow=1.0):
    """3D-tilted phone: ry/rx in degrees (rotation about vertical/horizontal axis)."""
    if alpha <= 0: return
    lay = phone_rgba(scr)
    f = 2600.0; hw, hh = PW / 2 * scale, PH / 2 * scale
    pts = []
    cyr, syr = math.cos(math.radians(ry)), math.sin(math.radians(ry))
    cxr, sxr = math.cos(math.radians(rx)), math.sin(math.radians(rx))
    czr, szr = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    for X, Y in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]:
        X, Y = X * czr - Y * szr, X * szr + Y * czr
        Z = 0.0
        X, Z = X * cyr, -X * syr
        Y, Z = Y * cxr - Z * sxr, Y * sxr + Z * cxr
        k = f / (f + Z); pts.append([cx + X * k, cy + Y * k])
    dst = np.float32(pts); src = np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]])
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(lay, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4] * alpha
    # soft shadow + warm glow
    sh = cv2.GaussianBlur(warped[..., 3], (0, 0), 40)[..., None]
    img *= (1 - .55 * sh * alpha)
    img += cv2.GaussianBlur(warped[..., 3], (0, 0), 70)[..., None] * np.array([.55, .32, .12], np.float32) * .35 * glow * alpha
    img[:] = img * (1 - a) + warped[..., :3] * a

# ----------------------------------------------------------------------------------------------- phone script (screen timeline)
# states: 0 empty | 1-3 groom name | 4 date | 5 time | 6-8 bride name | 9 date | 10 time | 11 result
GNAME, GDATE, GTIME = META[0]["ins"][0], META[0]["ins"][1], META[0]["ins"][2]
BNAME, BDATE, BTIME = META[5]["ins"][3], META[5]["ins"][4], META[5]["ins"][5]
BTN = META[10]["btn"]
P0 = 9.0
SCROLL = [(0, 0), (10.55, 0), (11.15, 300), (12.75, 300), (13.35, 880), (14.95, 880), (15.55, 1180), (16.25, 1180), (16.95, 1890), (99, 1890)]
STATES = [(0, 0), (11.30, 1), (11.45, 2), (11.60, 3), (12.00, 4), (12.45, 5), (13.55, 6), (13.70, 7), (13.85, 8), (14.25, 9), (14.70, 10), (16.20, 11)]
TAPS = [(11.20, GNAME), (11.85, GDATE), (12.30, GTIME), (13.45, BNAME), (14.10, BDATE), (14.55, BTIME), (15.85, BTN)]
REVEAL = 18.6                      # score lands

def scroll_at(t):
    for (a, ya), (b, yb) in zip(SCROLL, SCROLL[1:]):
        if a <= t < b:
            return ya + (yb - ya) * ease(ramp(t, a, b)) if ya != yb else ya
    return SCROLL[-1][1]
def state_at(t):
    s = 0
    for a, k in STATES:
        if t >= a: s = k
    return s
def tap_at(t):
    for a, box in TAPS:
        if a <= t <= a + .6: return (box[0] + box[2] * .5, box[1] + box[3] * .5), t - a
    return None, 0.0

# ----------------------------------------------------------------------------------------------- brand bits
LOTUS = None
def lotus(size):
    global LOTUS
    if LOTUS is None: LOTUS = np.asarray(Image.open(os.path.join(HERE, "..", "love_wrapped", "lotus_mask.png")).convert("L")).astype(np.float32) / 255
    m = cv2.resize(LOTUS, (size, int(size * LOTUS.shape[0] / LOTUS.shape[1])), interpolation=cv2.INTER_AREA)
    lay = np.zeros(m.shape + (4,), np.float32); lay[..., :3] = np.array(GOLD2) / 255; lay[..., 3] = m
    return lay

def bubble(name, msg, col):
    fn = font("Poppins-SemiBold.ttf", 26); fm = font("Poppins-Medium.ttf", 38)
    w = int(max(fn.getlength(name), fm.getlength(msg)) + 56); h = 118
    s = 2; im = Image.new("RGBA", (w * s + 40, h * s + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w * s, 20 + h * s), 30 * s, fill=(255, 252, 248, 245))
    d.polygon([(20 + 26 * s, 20 + h * s - 2), (20 + 8 * s, 20 + h * s + 18 * s - 20), (20 + 52 * s, 20 + h * s - 2)], fill=(255, 252, 248, 245))
    d.text((20 + 28 * s, 20 + 16 * s), name, font=font("Poppins-SemiBold.ttf", 26 * s), fill=col + (255,))
    d.text((20 + 28 * s, 20 + 50 * s), msg, font=font("Poppins-Medium.ttf", 38 * s), fill=(30, 24, 28, 255))
    im = im.resize((im.size[0] // s, im.size[1] // s), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    sh = np.zeros_like(a); sh[..., 3] = cv2.GaussianBlur(a[..., 3], (0, 0), 10) * .5
    return over_rgba(sh, a)
BUBBLES = None

def pill(txt, h=100, fs=40, bg=(122, 22, 52, 255), fg=CREAM, border=(242, 190, 98, 255)):
    f = font("Poppins-SemiBold.ttf", fs); w = int(f.getlength(txt) + 110)
    s = 2; im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), h * s // 2, fill=bg, outline=border, width=3 * s)
    ff = font("Poppins-SemiBold.ttf", fs * s); tw = ff.getlength(txt)
    asc, desc = ff.getmetrics(); bb = ff.getbbox("H")
    d.text(((w * s - tw) / 2, (h * s - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=ff, fill=fg + (255,))
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255

# ----------------------------------------------------------------------------------------------- scenes
def bg_galaxy(t, dark=.55, tint=.35):
    """Moody background: the golden kundli footage, slowed, blurred and washed in maroon (no baked-in text)."""
    u = (t * .35) % 7.0; u = u if u < 3.5 else 7.0 - u              # ping-pong over 3.5 s of clean footage
    g = clip("b").at(.2 + u)
    g = cv2.resize(cv2.GaussianBlur(cv2.resize(g, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 2.2), (W, H), interpolation=cv2.INTER_CUBIC)
    g = zoom(g, 1.15 + .05 * math.sin(t * .2), W / 2, H / 2, rot=t * 1.2)
    lum = g.mean(2, keepdims=True)
    g = DEEP * (1 - lum) * 1.1 + np.array([1.0, .78, .45], np.float32) * lum * 1.15
    yy = np.linspace(-1, 1, H)[:, None, None]
    g = g * (1 - dark * (.55 + .45 * np.abs(yy)))
    return np.clip(g, 0, 1).astype(np.float32)

def scene_A(t):              # 0 - 4.3  hook: the family question
    img = clip("a").at(min(t, 4.0))
    img = grade(img, warm=.05, con=1.08, sat=.98, lift=-.02)
    img = zoom(img, 1.0 + .10 * ease(t / 4.3), W / 2, 700)
    img = vignette(img, .6); img = bottom_shade(img, 1300, .55)
    global BUBBLES
    if BUBBLES is None:
        BUBBLES = [(0.55, 70, 780, bubble("Mummy", "Kundli mili?", (196, 46, 92)), 0),
                   (1.35, 1010, 980, bubble("Dadi", "Kitne gun mile?", (36, 128, 92)), 1),
                   (2.15, 70, 1180, bubble("Bua ji", "Pandit ji se puchha?", (120, 70, 200)), 0)]
    for s, x, y, lay, right in BUBBLES:
        p = ramp(t, s, s + .45)
        if p <= 0: continue
        sc = .4 + .6 * back(p, 2.2); cx = (x + lay.shape[1] / 2) if not right else (x - lay.shape[1] / 2)
        fl = 6 * math.sin(t * 2 + s)
        paste(img, lay, cx, y + fl, min(1, p * 3) * (1 - ramp(t, 3.95, 4.25)), sc)
    return img

yy_, xx_ = np.mgrid[0:H, 0:W]
TITLE_MASK = np.exp(-(((xx_ - W / 2) / 520) ** 2 + ((yy_ - 450) / 330) ** 2) ** 1.5)[..., None].astype(np.float32)
del yy_, xx_

def title_kitne(img, t):     # big kinetic "Kitne gun mile?"
    p = ramp(t, 4.25, 4.75); q = 1 - ramp(t, 7.4, 7.9)
    if p <= 0 or q <= 0: return
    l1 = text_layer("Kitne", "CormorantGaramond-Italic[wght].ttf", 170, wght=650, grad=((255, 236, 190), (226, 160, 70)))
    l2 = text_layer("gun mile?", "CormorantGaramond-Italic[wght].ttf", 170, wght=650, grad=((255, 236, 190), (226, 160, 70)))
    sc = 1.25 - .25 * eout(p)
    paste(img, l1, W / 2 - 40 * (1 - eout(p)), 300, eout(p) * q, sc)
    p2 = ramp(t, 4.45, 4.95)
    paste(img, l2, W / 2 + 40 * (1 - eout(p2)), 475, eout(p2) * q, 1.25 - .25 * eout(p2))
    sub = text_layer("36 GUNA  ·  8 KOOTS  ·  1 SAWAAL", "Poppins-SemiBold.ttf", 30, fill=CREAM, track=6)
    paste(img, sub, W / 2, 650, ease(ramp(t, 5.0, 5.5)) * q)

def scene_B(t):              # 4.3 - 9.0  golden kundli + meter "searching"
    lt = t - 4.3
    img = clip("b").at(min(lt, 4.45))
    img = grade(img, warm=.03, con=1.1, sat=1.05)
    s = 1.04 + .16 * ease(lt / 4.7)
    img = zoom(img, s, W / 2, 1000, rot=-2.0 * ease(lt / 4.7))
    img = vignette(img, .5)
    ta = ease(ramp(t, 4.2, 4.6)) * (1 - ease(ramp(t, 7.4, 7.9)))
    img = img * (1 - .72 * ta * TITLE_MASK)
    title_kitne(img, t)
    pm = ease(ramp(t, 5.3, 5.9)) * (1 - ease(ramp(t, 8.2, 8.6)))
    guna_meter(img, W / 2, 1180, 170, 0, t, pm, search=True)
    particles(img, t, .8)
    return img

def scene_C(t):              # 9.0 - 22.6  the phone demo
    img = bg_galaxy(t)
    particles(img, t, 1.0)
    ft = ramp(t, 9.0, 9.85)                                  # fly-in
    sc = .35 + .65 * eout(ft); ry = 35 * (1 - eout(ft)) + 5 * math.sin(t * .7)
    rx = -4 + 2.5 * math.sin(t * .5); rz = -6 * (1 - eout(ft)) + .8 * math.sin(t * .6)
    bob = 10 * math.sin(t * 1.1)
    push = ease(ramp(t, REVEAL - .1, REVEAL + .9)) * (1 - ease(ramp(t, 21.4, 22.4)))
    sc *= (1 + .06 * push)
    scr = screen_img(state_at(t), scroll_at(t), *tap_at(t))
    if t >= 16.2:                                            # glow the score on screen after reveal
        pass
    draw_phone(img, scr, W / 2, 1015 + bob + 20 * push, sc * .9, ry, rx, rz, alpha=min(1, ft * 2.5), glow=1 + .8 * push)
    # header text above phone
    a = ease(ramp(t, 9.6, 10.2)) * (1 - ease(ramp(t, 16.0, 16.4)))
    paste(img, text_layer("FREE  ·  36-POINT", "Poppins-SemiBold.ttf", 34, fill=GOLD2, track=8), W / 2, 215, a)
    paste(img, text_layer("Kundli Match", "CormorantGaramond-Italic[wght].ttf", 120, wght=650, grad=((255, 240, 205), (232, 172, 84))), W / 2, 320, a)
    # meter counts up as the result arrives
    m_a = ease(ramp(t, 16.3, 16.8))
    lit = 29 * eout(ramp(t, 16.6, REVEAL))
    pop = 1 + .18 * math.exp(-((t - REVEAL) / .12) ** 2) if t > REVEAL - .3 else 1
    guna_meter(img, W / 2, 255, 135 * pop, lit, t, m_a * (1 - ease(ramp(t, 22.2, 22.6))), glow=1 + 1.2 * math.exp(-max(0, t - REVEAL) * 2) * (t > REVEAL), sub="GOOD MATCH" if t >= REVEAL else "/ 36 GUNA")
    # burst at reveal
    if REVEAL <= t <= REVEAL + .6:
        img[:] = flash(img, .5 * (1 - ramp(t, REVEAL, REVEAL + .6)), (1, .86, .55))
    if t < 9.35: img[:] = flash(img, 1 - ramp(t, 9.0, 9.35), (1, .9, .7))
    return img

E_CUTS = [(22.6, "d", 0.0), (24.5, "e1", 0.1), (26.3, "e2", 1.0), (28.1, "e3", 0.0)]
def scene_D(t):              # 22.6 - 30.0  payoff
    seg = max(i for i, c in enumerate(E_CUTS) if t >= c[0])
    st, nm, off = E_CUTS[seg]; lt = t - st
    img = clip(nm).at(off + lt)
    img = grade(img, warm=.04, con=1.05, sat=1.06)
    img = zoom(img, 1.06 + .05 * ease(lt / 1.9) + .08 * math.exp(-lt * 9), W / 2, H / 2)
    if lt < .22: img = zoom_blur(img, .10 * (1 - lt / .22))
    img = vignette(img, .45); img = bottom_shade(img, 1050, .72)
    if lt < .14: img = flash(img, .55 * (1 - lt / .14))
    # kinetic lines
    def kin(txt, s, e, y, size=112):
        p = ramp(t, s, s + .45); q = 1 - ramp(t, e - .3, e)
        if p > 0 and q > 0:
            lay = text_layer(txt, "CormorantGaramond-Italic[wght].ttf", size, wght=650, grad=((255, 244, 214), (236, 178, 90)))
            paste(img, lay, W / 2, y + 30 * (1 - eout(p)), eout(p) * q, 1.12 - .12 * eout(p))
    kin("Gun bhi milenge…", 23.15, 26.2, 1330, 118)
    kin("aur dil bhi.", 24.55, 26.2, 1460, 118)
    kin("Ab rishta pakka.", 26.4, 29.9, 1400, 124)
    # score badge
    ba = ease(ramp(t, 22.75, 23.2)) * (1 - ease(ramp(t, 29.6, 30.0)))
    paste(img, pill("29/36 GUNA  ·  GOOD MATCH", h=70, fs=28), W / 2, 1640, ba)
    particles(img, t, .5)
    return img

def scene_E(t):              # 30.0 - 38.5  CTA
    img = bg_galaxy(t, dark=.62, tint=.55)
    particles(img, t, 1.0)
    ft = ramp(t, 30.0, 30.8)
    sc = .78 * (.5 + .5 * eout(ft)); ry = -25 * (1 - eout(ft)) + 4 * math.sin(t * .7)
    scr = screen_img(0, 0)
    draw_phone(img, scr, W / 2, 960 + 8 * math.sin(t * 1.1), sc, ry, -3 + 2 * math.sin(t * .5), 0, alpha=min(1, ft * 2.5))
    a = ease(ramp(t, 30.3, 30.9))
    ll = lotus(120); paste(img, ll, W / 2, 130, a)
    paste(img, text_layer("SHAADI MANGALAM", "Poppins-SemiBold.ttf", 32, fill=CREAM, track=9), W / 2, 230, a)
    paste(img, text_layer("Kitne gun mile?  Abhi jaaniye.", "CormorantGaramond-Italic[wght].ttf", 76, wght=650, grad=((255, 240, 205), (232, 172, 84))), W / 2, 318, ease(ramp(t, 30.7, 31.3)))
    pa = ease(ramp(t, 31.6, 32.1)); pulse = 1 + .035 * math.sin((t - 31.6) * 5) * (t > 32.1)
    paste(img, pill("Match Kundli  ·  FREE", h=112, fs=44), W / 2, 1545, pa, (.85 + .15 * back(pa)) * pulse)
    paste(img, text_layer("shaadimangalam.com/kundli-match", "Poppins-Medium.ttf", 36, fill=CREAM), W / 2, 1648, ease(ramp(t, 32.1, 32.6)))
    if t < 30.25: img[:] = flash(img, 1 - ramp(t, 30.0, 30.25), (1, .9, .7))
    img[:] = img * (1 - ease(ramp(t, 37.9, 38.5)))
    return img

def frame(t):
    if t < 4.3:
        img = scene_A(t)
        if t > 4.05: img = zoom_blur(img, .25 * ramp(t, 4.05, 4.3))
    elif t < 9.0:
        img = scene_B(t)
        if t < 4.5: img = flash(zoom_blur(img, .2 * (1 - ramp(t, 4.3, 4.5))), .6 * (1 - ramp(t, 4.3, 4.5)))
        if t > 8.55: img = flash(zoom_blur(zoom(img, 1 + 1.5 * ease(ramp(t, 8.55, 9.0)), W / 2, 1100), .3 * ramp(t, 8.55, 9.0)), .9 * ramp(t, 8.7, 9.0) ** 2, (1, .9, .7))
    elif t < 22.6:
        img = scene_C(t)
        if t > 22.35: img = zoom_blur(img, .25 * ramp(t, 22.35, 22.6))
    elif t < 30.0:
        img = scene_D(t)
        if t > 29.75: img = zoom_blur(img, .25 * ramp(t, 29.75, 30.0))
    else:
        img = scene_E(t)
    captions(img, t)
    # gentle film grain
    g = np.random.default_rng(int(t * FPS)).normal(0, .012, (H // 2, W // 2, 1)).astype(np.float32)
    img = img + cv2.resize(g, (W, H))[..., None]
    return np.clip(img, 0, 1)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--stills":
        ts = [float(x) for x in sys.argv[3].split(",")]; out = sys.argv[4]; os.makedirs(out, exist_ok=True)
        for tt in ts:
            Image.fromarray((frame(tt) * 255).astype(np.uint8)).save(os.path.join(out, f"t{tt:05.2f}.jpg"), quality=92)
        print("stills", len(ts)); sys.exit()
    OUT = sys.argv[1]; a, b = float(sys.argv[2]), float(sys.argv[3])
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    i0, i1 = int(round(a * FPS)), int(round(b * FPS))
    for i in range(i0, i1):
        enc.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
        if (i - i0) % 60 == 0: print(f"{i}/{i1}", flush=True)
    enc.stdin.close(); enc.wait(); print("wrote", OUT)
