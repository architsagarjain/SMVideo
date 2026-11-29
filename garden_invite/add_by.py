"""Adds an italic 'by' above the 'Shaadi Mangalam' title (fades and rises in as the title forms).
Usage: python3 add_by.py IN.mp4 OUT.mp4"""
import sys, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
IN, OUT = sys.argv[1:3]; W, H, FPS = 1080, 1920, 24
f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "DMSerifDisplay-Italic.ttf"), 62)
l, t, r, b = f.getbbox("by"); im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10 - l, 10 - t), "by", font=f, fill=(96, 44, 70, 255))
L = np.asarray(im, np.float32) / 255; h, w = L.shape[:2]; CX, CY, T0 = 547, 328, 5.9      # centred over 'Shaadi' (x 400-695, top y 383)
def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
src = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12",
                        "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = src.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32); p = smooth((n / FPS - T0) / .6)
    if p > 0:
        x0, y0 = int(CX - w / 2), int(CY - h / 2 + (1 - p) * 14); al = L[..., 3:4] * p
        img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - al) + L[..., :3] * 255 * al
    enc.stdin.write(img.astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print("frames", n)
