"""Clean cut-out of the 900-ton crane from 900t_19.jpg. The sky is bright blue-white and everything on the crane (orange steel, black boom, ropes) is dark in the
blue channel, so coverage is read from blue and the sky's share is then taken back out of every pixel. Writes .work/big_rgba.npz."""
import cv2, numpy as np
from scipy import ndimage as ni
T = cv2.imread('assets/sites/900t_19.jpg').astype(np.float32); H, W = T.shape[:2]; SK = 3330
low = np.zeros((H, W), np.float32); l = cv2.imread('assets/masks/900t_low.png', 0).astype(np.float32) / 255; l[2440:, 880:] = 0; l[2560:, :225] = 0; low[1300:4000, 1900:3120] = l
# smooth sky, fitted to clean sky only
s = 8; t = cv2.resize(T[:SK], (W // s, SK // s), interpolation=cv2.INTER_AREA); h, w = t.shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32); X = (xx / w - .5).ravel(); Y = (yy / h - .5).ravel()
Q = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y, X ** 3, Y ** 3, X * X * Y, X * Y * Y], 1); sd = cv2.blur(t[..., 0] ** 2, (7, 7)) - cv2.blur(t[..., 0], (7, 7)) ** 2; ok = ((t[..., 0] > 165) & (sd < 12) & (t[..., 0] - t[..., 2] > -8)).ravel()
for _ in range(6):
    co = np.linalg.lstsq(Q[ok], t.reshape(-1, 3)[ok], rcond=None)[0]; r = np.abs(t.reshape(-1, 3) - Q @ co).max(1); ok = ok & (r < 14)
sky = cv2.resize((Q @ co).reshape(h, w, 3).astype(np.float32), (W, SK), interpolation=cv2.INTER_CUBIC); print('sky fit', ok.mean().round(3), r[ok].mean().round(2))
hold = np.zeros((SK, W), np.uint8); cv2.fillPoly(hold, [np.int32([(1020, 0), (1140, 0), (2100, 380), (2560, 640), (3119, 2400), (3119, SK), (1960, SK), (1870, 1500), (1830, 1060), (1480, 640), (1010, 130)])], 1)
F0 = 62.; a = np.clip((sky[..., 0] - T[:SK, :, 0]) / (sky[..., 0] - F0), 0, 1); a = np.clip((a - .07) / .86, 0, 1) * hold
solid = ni.binary_erosion(ni.binary_opening(low[:SK] > .9, iterations=9), iterations=3); solid &= (np.abs(T[:SK] - sky).max(2) > 34) & (cv2.blur((np.abs(T[:SK] - sky).max(2) > 34).astype(np.float32), (25, 25)) > .8); xx1, yy1 = np.meshgrid(np.arange(W), np.arange(SK)); solid &= (yy1 > 2850) | (xx1 < 2150 + (yy1 - 1000) * .11); a = np.maximum(a, solid)              # boom and machinery: no holes
lab, n = ni.label(a > .25, structure=np.ones((3, 3))); z = ni.sum(a > .25, lab, range(1, n + 1)); a *= cv2.dilate(np.isin(lab, 1 + np.where(z > 260)[0]).astype(np.uint8), np.ones((3, 3)))
F = np.where(a[..., None] > .06, (T[:SK] - (1 - a[..., None]) * sky) / np.maximum(a[..., None], .06), T[:SK]); lim = sky.min(2) - 40; F = np.clip(F, 0, 255)
faint = np.clip((.75 - a) / .5, 0, 1)[..., None]; near = cv2.erode(np.where(a[..., None] > .6, F, 255).astype(np.uint8), np.ones((7, 7))).astype(np.float32); near = np.where(near > 200, np.float32([58, 56, 60]), near); F = F * (1 - faint) + near * faint      # edge pixels borrow the colour of the steel they belong to
A = np.zeros((H, W), np.float32); A[:SK] = a; body = low.copy(); op = ni.binary_opening(low > .5, iterations=7); body *= cv2.dilate(op.astype(np.uint8), np.ones((5, 5))); body = np.clip((body - .45) / .5, 0, 1); m = np.clip((np.arange(H) - (SK - 60)) / 60, 0, 1)[:, None]; A = np.where(np.arange(H)[:, None] < SK, np.maximum(A * (1 - m * 0), 0), body)
I = T.copy(); I[:SK] = F
row = 3300; o = A.copy()                                                  # ropes run on behind the counterweights instead of stopping at the tree line
for x0, x1, sl, y1 in ((2380, 2560, .125, 3520), (2560, 2680, -.52, 3475)):
    for y in range(row, y1):
        d = int(round((y - row) * sl)); src = o[row - 4, x0:x1]; t0 = x0 + d; seg = A[y, t0:t0 + x1 - x0]; g = src > seg; I[y, t0:t0 + x1 - x0][g] = I[row - 4, x0:x1][g]; A[y, t0:t0 + x1 - x0] = np.maximum(seg, src)
A = A.astype(np.float32)
np.savez_compressed('.work/big_rgba.npz', img=np.clip(I, 0, 255).astype(np.uint8), a=(A * 255).astype(np.uint8))
S = '/tmp/claude-0/-home-user-SMVideo/f65f48f7-15f8-573f-acdd-656cd7db24a8/scratchpad/express/'; v = I * A[..., None] + np.float32([170, 80, 10]) * (1 - A[..., None])
r = [v[0:1000, 1000:2000], v[700:1700, 1800:2800], v[2000:3000, 1950:2950], v[2850:4110, 1860:3120]]; cv2.imwrite(S + 'm19.png', np.vstack([np.hstack([cv2.resize(q, (1000, 1000), interpolation=cv2.INTER_AREA) for q in r[:2]]), np.hstack([cv2.resize(q, (1000, 1000), interpolation=cv2.INTER_AREA) for q in r[2:]])]).astype(np.uint8))

# ---- the red crane: same idea, pale sky behind red steel. White lettering and the chrome ram are held solid by hand-drawn outlines.
R = cv2.imread('assets/sites/drive_03.jpg').astype(np.float32); z = np.load('.work/red_rgba.npz'); I0, A0 = z['img'].astype(np.float32), z['a'].astype(np.float32) / 255; H, W = A0.shape; Y1 = 1002
yy, xx = np.mgrid[:Y1, :W].astype(np.float32); X, Y = xx / W - .5, yy / Y1 - .5; Q = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y], -1); P = I0[:Y1]
ok = (P.min(2) > 178) & (np.ptp(P, axis=2) < 46) & (cv2.dilate((A0[:Y1] > .3).astype(np.uint8), np.ones((9, 9))) == 0) & (xx > 330) & (xx < 960) & (yy < 990)
for _ in range(4): co = np.linalg.lstsq(Q[ok][::7], P[ok][::7], rcond=None)[0]; ok &= np.abs(P - Q @ co).max(2) < 16
B = (Q @ co).astype(np.float32); zone = cv2.dilate((A0[:Y1] > .2).astype(np.uint8), np.ones((5, 5))); a = np.clip(((B - P) / (B - np.float32([70, 70, 120]))).max(2), 0, 1); a = np.clip((a - .10) / .72, 0, 1) * zone
poly = lambda q: cv2.fillPoly(np.zeros((Y1, W), np.uint8), [np.int32(q)], 1)
keep = poly([(722, 612), (757, 592), (817, 694), (861, 768), (908, 834), (988, 966), (1004, 986), (1004, 1001), (948, 1001), (898, 910), (805, 752), (779, 718)]) | poly([(793, 753), (803, 753), (836, 864), (827, 866)])
kr = np.zeros_like(keep); kr[:, :-3] = keep[:, 3:]; keep = keep & kr; core = ni.binary_erosion(ni.binary_opening(a > .8, iterations=3), iterations=2); a = np.maximum(a, np.maximum(keep, core)); up = cv2.resize(A0[:Y1], (W, Y1)); 
a[(xx > 1003 + (yy - 966) * .2) & (yy < 984) & (keep == 0)] = 0; br = (P.min(2) > 176) & (np.ptp(P, axis=2) < 40) & (yy > 940) & (keep == 0); a[br] = 0
lab, n = ni.label(a > .3, structure=np.ones((3, 3))); z = ni.sum(a > .3, lab, range(1, n + 1)); a *= cv2.dilate(np.isin(lab, 1 + np.where(z > 150)[0]).astype(np.uint8), np.ones((3, 3)))
F = np.clip((P - (1 - a[..., None]) * B) / np.maximum(a[..., None], .08), 0, 255); dk = np.where(a[..., None] > .7, F, 255).min(2, keepdims=True); near = np.where(a[..., None] > .7, F, 300.); wsum = cv2.blur((a > .7).astype(np.float32), (7, 7))[..., None]; near = cv2.blur(np.where(a[..., None] > .7, F, 0), (7, 7)) / np.maximum(wsum, 1e-3); near = np.where(wsum > .02, near, np.float32([52, 46, 62])); f = np.clip((.8 - a) / .4, 0, 1)[..., None]; F = F * (1 - f) + near * f
J, K = I0.copy(), A0.copy(); J[:Y1] = F; K[:Y1] = a; np.savez_compressed('.work/red2_rgba.npz', img=np.clip(J, 0, 255).astype(np.uint8), a=(K * 255).astype(np.uint8))
v = J * K[..., None] + np.float32([170, 80, 10]) * (1 - K[..., None]); cv2.imwrite(S + 'mred.png', np.hstack([cv2.resize(v[60:560, 380:880], (1100, 1100), interpolation=3), cv2.resize(v[560:1010, 640:1090], (1100, 1100), interpolation=3), cv2.resize(v[930:1200, 540:1200], (1100, 450), interpolation=3).repeat(1, 0) if 0 else cv2.copyMakeBorder(cv2.resize(v[930:1200, 540:1200], (1320, 540), interpolation=3), 0, 560, 0, 0, 0)]).astype(np.uint8))
