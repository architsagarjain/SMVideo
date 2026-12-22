"""Zoom in slightly and keep the circle of kids centred (overhead shot, 1280x720 in and out).

Tracks the group's bounding box every frame (maroon uniforms + dark hair against the light floor),
smooths its centre over ~1.7 s so the frame glides instead of jittering, and crops at a constant
zoom that keeps every child in shot. Raw frames are piped to ffmpeg (video only).
Usage: python3 tools/reframe.py in.mp4 out_silent.mp4 [zoom]
"""
import subprocess, sys
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d

SRC, OUT = sys.argv[1], sys.argv[2]
ZOOM = float(sys.argv[3]) if len(sys.argv) > 3 else 1.12
W, H = 1280, 720


def group_box(frame):
    s = cv2.resize(frame, (320, 180), interpolation=cv2.INTER_AREA).astype(np.int16)
    b, g, r = s[..., 0], s[..., 1], s[..., 2]
    lum = (r + g + b) / 3
    m = ((r - g > 35) & (lum < 130)) | (lum < 55)
    m[:40, :40] = False                     # potted plant, top-left corner
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    ys, xs = np.nonzero(m)
    if len(xs) < 50:
        return None
    x0, x1 = np.percentile(xs, [1, 99]); y0, y1 = np.percentile(ys, [1, 99])
    return [x0 * 4, y0 * 4, x1 * 4, y1 * 4]


cap = cv2.VideoCapture(SRC)
fps = cap.get(cv2.CAP_PROP_FPS)
boxes = []
while True:
    ok, f = cap.read()
    if not ok: break
    boxes.append(group_box(f))
cap.release()
last = next(b for b in boxes if b)
for i, b in enumerate(boxes):                  # fill any missed detections
    boxes[i] = b or last; last = boxes[i]
b = np.array(boxes, float)
cx = gaussian_filter1d((b[:, 0] + b[:, 2]) / 2, 25, mode="nearest")
cy = gaussian_filter1d((b[:, 1] + b[:, 3]) / 2, 25, mode="nearest")
cw, ch = W / ZOOM, H / ZOOM
x0 = np.clip(cx - cw / 2, 0, W - cw); y0 = np.clip(cy - ch / 2, 0, H - ch)

cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
       "-r", f"{fps}", "-i", "-", "-an", "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
cap = cv2.VideoCapture(SRC)
for i in range(len(b)):
    ok, f = cap.read()
    if not ok: break
    M = np.float32([[ZOOM, 0, -x0[i] * ZOOM], [0, ZOOM, -y0[i] * ZOOM]])
    p.stdin.write(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).tobytes())
p.stdin.close(); p.wait()
print(f"frames {len(b)}  zoom {ZOOM}  crop x {x0.min():.0f}-{x0.max():.0f}  y {y0.min():.0f}-{y0.max():.0f}")
