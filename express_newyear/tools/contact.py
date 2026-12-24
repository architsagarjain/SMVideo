"""python3 -I tools/contact.py OUT.png COLS DIR... : numbered contact sheet of rendered frames"""
import cv2, sys, glob, os, numpy as np
o, n = sys.argv[1], int(sys.argv[2]); R = []
for d in sys.argv[3:]:
    for p in sorted(glob.glob(d + '/*.png')):
        a = cv2.imread(p, -1); a = cv2.resize(a, (270, 338), interpolation=cv2.INTER_AREA)
        if a.shape[2] == 4: t = a[..., 3:] / 255.; a = (a[..., :3] * t + np.array([150, 170, 200]) * (1 - t)).astype(np.uint8)
        a = a[..., :3].copy(); cv2.putText(a, os.path.basename(p)[:4], (6, 330), 0, .5, (0, 255, 255), 1); R.append(a)
while len(R) % n: R.append(np.zeros_like(R[0]))
cv2.imwrite(o, np.vstack([np.hstack(R[i:i + n]) for i in range(0, len(R), n)]))
