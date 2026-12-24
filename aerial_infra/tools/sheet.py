"""Contact sheet with frame numbers: python3 tools/sheet.py video.mp4 out.png first_frame f1 f2 ..."""
import sys, cv2, numpy as np
v = cv2.VideoCapture(sys.argv[1]); base = int(sys.argv[3]); ims = []
for f in map(int, sys.argv[4:]):
    v.set(cv2.CAP_PROP_POS_FRAMES, f - base); ok, im = v.read(); im = cv2.resize(im, (324, 405), interpolation=cv2.INTER_AREA)
    cv2.putText(im, str(f), (250, 396), 0, .6, (0, 0, 0), 4); cv2.putText(im, str(f), (250, 396), 0, .6, (0, 255, 255), 1); ims.append(im)
while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
