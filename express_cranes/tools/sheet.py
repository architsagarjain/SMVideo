"""python3 tools/sheet.py OUT.png VIDEO:first:nth ...  every frame of each clip on one sheet, labelled with film frame numbers"""
import sys, cv2, numpy as np
ims = []
for a in sys.argv[2:]:
    p, st, nth = a.rsplit(':', 2); v = cv2.VideoCapture(p); i = 0
    while True:
        ok, im = v.read()
        if not ok: break
        im = cv2.resize(im, (288, 360), interpolation=cv2.INTER_AREA); t = str(int(st) + i * int(nth)); cv2.putText(im, t, (228, 352), 0, .55, (0, 0, 0), 4); cv2.putText(im, t, (228, 352), 0, .55, (0, 255, 255), 1); ims.append(im); i += 1
C = 10
while len(ims) % C: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(ims[i:i + C]) for i in range(0, len(ims), C)]))
