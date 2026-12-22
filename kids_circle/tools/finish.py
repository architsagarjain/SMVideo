"""Add the 'Tiny Steps, Safe Journeys' line over the video and append the school end screen.

Input is the reframed, silent video; output is the silent final video (audio is added by build.sh).
Usage: python3 tools/finish.py reframed.mp4 out_silent.mp4 [--stills t1 t2 ...]
"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
W, H, FPS = 1280, 720, 30
NAVY = (27, 60, 143)
GREEN = (46, 150, 62)
TAGLINE = "Tiny Steps, Safe Journeys"
SCHOOL = "American Montessori Public School"
TAG_IN, TAG_OUT = 0.8, 7.0          # seconds the line is on screen over the video
TAG_Y = 482                          # pill centre: open floor inside the ring, below the teacher
END_LEN, XFADE = 4.2, 0.7           # end screen length, crossfade into it
BADGE_D, BADGE_M = 112, 22          # corner logo diameter and margin (px)


def font(weight, size):
    return ImageFont.truetype(os.path.join(ASSETS, "fonts", f"fredoka-latin-{weight}-normal.woff"), size)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_back(x, s=1.6):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def tagline_layer():
    """Navy pill with the line in white, as premultiplied-ready RGBA (numpy float)."""
    f = font(600, 34)
    x0, y0, x1, y1 = f.getbbox(TAGLINE)
    tw, th = x1 - x0, y1 - y0
    pw, ph = tw + 56, th + 26
    pad = 24
    img = Image.new("RGBA", (pw + 2 * pad, ph + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 6, pad + pw, pad + ph + 6), ph // 2, fill=(0, 0, 0, 90))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((pad, pad, pad + pw, pad + ph), ph // 2, fill=NAVY + (232,))
    d.ellipse((pad + 24, pad + ph // 2 - 6, pad + 36, pad + ph // 2 + 6), fill=GREEN + (255,))
    d.ellipse((pad + pw - 36, pad + ph // 2 - 6, pad + pw - 24, pad + ph // 2 + 6), fill=GREEN + (255,))
    d.text((pad + (pw - tw) // 2 - x0, pad + (ph - th) // 2 - y0), TAGLINE, font=f, fill=(255, 255, 255, 255))
    return np.asarray(img).astype(np.float32)


def logo_image(size):
    im = Image.open(os.path.join(ASSETS, "school_logo.png")).convert("RGB")
    w, h = im.size
    s = 4
    m = Image.new("L", (w * s, h * s), 0)
    ImageDraw.Draw(m).ellipse((3 * s, 2 * s, (w - 3) * s, (h - 2) * s), fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    im.putalpha(m)
    return im.resize((size, int(size * h / w)), Image.LANCZOS)


def text_img(text, f, color):
    x0, y0, x1, y1 = f.getbbox(text)
    img = Image.new("RGBA", (x1 - x0 + 4, y1 - y0 + 8), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((2 - x0, 4 - y0), text, font=f, fill=color + (255,))
    return img


class EndScreen:
    def __init__(self):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
        tint = np.clip(r * 1.4, 0, 1)[..., None]
        self.bg = Image.fromarray((255 * (1 - tint) + np.array([228, 236, 250], np.float32) * tint).astype(np.uint8))
        self.logo = logo_image(300)
        self.name = text_img(SCHOOL, font(600, 46), NAVY)
        self.tag = text_img(TAGLINE, font(500, 32), GREEN)
        sh = Image.new("RGBA", (self.logo.width + 80, self.logo.height + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((40, 52, 40 + self.logo.width, 52 + self.logo.height), fill=(10, 30, 80, 70))
        self.shadow = sh.filter(ImageFilter.GaussianBlur(16))

    def frame(self, t):
        img = self.bg.copy().convert("RGBA")
        cx, ly = W // 2, 250
        p = ease_back((t - 0.15) / 0.75)
        a = ease((t - 0.15) / 0.4)
        if a > 0:
            sz = max(1, int(self.logo.width * (0.72 + 0.28 * p)))
            lg = self.logo.resize((sz, int(sz * self.logo.height / self.logo.width)), Image.LANCZOS)
            sh = self.shadow.resize((sz + int(80 * sz / self.logo.width),) * 2, Image.LANCZOS)
            for layer, (ox, oy) in ((sh, (cx - sh.width // 2, ly - sh.height // 2)), (lg, (cx - lg.width // 2, ly - lg.height // 2))):
                l2 = layer.copy(); l2.putalpha(l2.getchannel("A").point(lambda v: int(v * a)))
                img.alpha_composite(l2, (ox, oy))
        for im, at, y in ((self.name, 0.85, 455), (self.tag, 1.25, 522)):
            q = ease((t - at) / 0.6)
            if q <= 0: continue
            l2 = im.copy(); l2.putalpha(l2.getchannel("A").point(lambda v: int(v * q)))
            img.alpha_composite(l2, (cx - im.width // 2, int(y + (1 - q) * 18)))
        # small green divider between name and tagline
        q = ease((t - 1.05) / 0.5)
        if q > 0:
            d = ImageDraw.Draw(img); half = int(70 * q)
            d.rounded_rectangle((cx - half, 508, cx + half, 512), 2, fill=GREEN + (255,))
        return np.asarray(img.convert("RGB"))[..., ::-1].astype(np.float32)


def badge_layer():
    """Small round school logo with a white ring and soft shadow, for the top-left corner."""
    ring = 5
    pad = 16
    size = BADGE_D + 2 * pad
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sh = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((pad, pad + 4, pad + BADGE_D, pad + BADGE_D + 4), fill=(0, 0, 0, 110))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6)))
    s = 4
    disc = Image.new("L", (BADGE_D * s, BADGE_D * s), 0)
    ImageDraw.Draw(disc).ellipse((0, 0, BADGE_D * s - 1, BADGE_D * s - 1), fill=255)
    disc = disc.resize((BADGE_D, BADGE_D), Image.LANCZOS)
    white = Image.new("RGBA", (BADGE_D, BADGE_D), (255, 255, 255, 255)); white.putalpha(disc)
    img.alpha_composite(white, (pad, pad))
    lg = logo_image(BADGE_D - 2 * ring)
    img.alpha_composite(lg, (pad + ring, pad + ring + (BADGE_D - 2 * ring - lg.height) // 2))
    return np.asarray(img).astype(np.float32)


def overlay_badge(frame, layer):
    lh, lw = layer.shape[:2]
    x = y = BADGE_M - 16
    al = layer[..., 3:] / 255
    frame[y:y + lh, x:x + lw] = frame[y:y + lh, x:x + lw] * (1 - al) + layer[..., 2::-1] * al
    return frame


def overlay_tagline(frame, t, layer):
    a = ease((t - TAG_IN) / 0.6) * (1 - ease((t - TAG_OUT) / 0.6))
    if a <= 0: return frame
    lh, lw = layer.shape[:2]
    x = (W - lw) // 2
    y = int(TAG_Y - lh / 2 + (1 - ease((t - TAG_IN) / 0.6)) * 10)
    al = layer[..., 3:] / 255 * a
    sub = frame[y:y + lh, x:x + lw]
    frame[y:y + lh, x:x + lw] = sub * (1 - al) + layer[..., 2::-1] * al
    return frame


def main():
    src, out = sys.argv[1], sys.argv[2]
    stills = [float(v) for v in sys.argv[4:]] if len(sys.argv) > 3 and sys.argv[3] == "--stills" else None
    layer = tagline_layer()
    badge = badge_layer()
    end = EndScreen()
    cap = cv2.VideoCapture(src)
    frames_v = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    n_end = int(round(END_LEN * FPS)); n_x = int(round(XFADE * FPS))
    total = frames_v + n_end - n_x
    if stills is None:
        cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    want = {int(round(s * FPS)) for s in (stills or [])}
    last = None
    for i in range(total):
        t = i / FPS
        if i < frames_v:
            ok, f = cap.read()
            f = f.astype(np.float32) if ok else last
            last = f
            f = overlay_badge(overlay_tagline(f.copy(), t, layer), badge)
        else:
            f = overlay_badge(last.copy(), badge)
        if i >= frames_v - n_x:
            te = (i - (frames_v - n_x)) / FPS
            e = end.frame(te)
            k = ease(te / XFADE)
            f = f * (1 - k) + e * k
        if stills is None:
            p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        elif i in want:
            cv2.imwrite(f"{out}_{t:05.2f}.png", np.clip(f, 0, 255).astype(np.uint8))
    if stills is None:
        p.stdin.close(); p.wait()
    print(f"video frames {frames_v}, end screen {n_end} (xfade {n_x}), total {total} = {total / FPS:.2f}s")


if __name__ == "__main__":
    main()
