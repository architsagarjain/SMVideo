"""The website's own photo of the 900-ton crane, whole and brightened -> assets/x900.png (crane), assets/x900_shadow.png (ground shadow, same frame).
The product photo is cropped at both sides; the spec banner carries the same photo uncropped, so the missing slivers come from there."""
import cv2, numpy as np
w = cv2.imread('assets/x900_white.jpg'); b = cv2.imread('assets/x900_banner.jpg'); f = cv2.imread('.work/f900.png', -1) if __import__('os').path.exists('.work/f900.png') else cv2.imread('../express_cranes/video/public/x/f_xcmg-xca900l8-1.png', -1)
P = 60; W = 790 + 2 * P; M = np.float32([[1.03456665, 0, -25.617 + P], [0, 1.03456665, 15.60666]]); B = cv2.warpAffine(b, M, (W, 608), flags=cv2.INTER_CUBIC).astype(np.float32)
I = np.full((608, W, 3), 255, np.float32); I[:, P:P + 790] = w; C = I.copy(); A = np.zeros((608, W), np.float32); h = f.shape[0]; C[127:127 + h, P:P + 790] = np.where(f[..., 3:] > 0, f[..., :3], C[127:127 + h, P:P + 790]); A[127:127 + h, P:P + 790] = f[..., 3] / 255.
d = np.abs(I - B).max(2); hole = (I.min(2) > 222) & (d > 55); A = np.where(cv2.dilate(hole.astype(np.uint8), np.ones((2, 2))) > 0, np.minimum(A, np.clip((250 - I.min(2)) / 60, 0, 1)), A); A[:, P + 90:P + 100][430:460] = 0
K = 8                                                                    # hand-drawn outlines, drawn 8x and averaged down
def poly(*pts): m = np.zeros((608 * K, W * K), np.uint8); cv2.fillPoly(m, [np.int32([(x * K, y * K) for x, y in pts])], 255); return cv2.resize(m, (W, 608), interpolation=cv2.INTER_AREA) / 255.
L = poly((63, 431.5), (61, 433), (56.4, 450), (52, 496.6), (63, 496.8)); L[:, 61:] = 0
R = np.maximum.reduce([poly((846, 261), (851.6, 261.4), (849.6, 274), (846, 274)), poly((846, 275.6), (853.8, 276.2), (850.4, 288), (851.2, 290), (850.6, 297.6), (846, 299)), poly((836, 333), (886.7, 331.4), (892.5, 336.8), (886.7, 338.2), (841, 340)), poly((846, 400.6), (856.2, 401.4), (856.2, 407), (846, 407.4))]); R[:, :849] = 0
E = np.maximum(L, R); a2 = cv2.dilate(E.astype(np.float32), np.ones((3, 3))) > 0; C = np.where((a2 & (A < .5))[..., None], B * np.where(np.arange(W) > 400, 1.10, 1.0)[None, :, None], C); C[:, 58:62] = np.where(E[:, 58:62, None] + A[:, 58:62, None] > 0, B[:, 58:62], C[:, 58:62]); A = np.maximum(A, E); A[:, 60:62] = np.maximum(A[:, 60:62], (A[:, 62:63] > .9) * 1.)
A[446:, 145:] = 0
yy, xx = np.mgrid[:608, :W]; eye = (I.min(2) > 214) & (xx < 330) & (yy < 330) & ~((xx > 238) & (xx < 276) & (yy > 218) & (yy < 246)); A[cv2.dilate(eye.astype(np.uint8), np.ones((2, 2))) > 0] = 0    # sky showing through the lifting eyes
# colour runs out past the edge so scaling never picks up white
m = (A > .92).astype(np.uint8); _, lab = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(m); idx = np.zeros(lab.max() + 1, int); idx[lab[ys, xs]] = np.arange(len(ys)); near = C[ys[idx[lab]], xs[idx[lab]]]; pale = (C.min(2) > np.minimum(near.min(2) + 60, 200)) & (A < .92); C = np.where(((A < .15) | pale)[..., None], near, C)
y0, y1 = 100, 560; S = 2.4; sz = (round(W * S), round((y1 - y0) * S)); C = cv2.resize(np.clip(C[y0:y1], 0, 255), sz, interpolation=cv2.INTER_LANCZOS4); A = np.clip((cv2.resize(A[y0:y1], sz, interpolation=cv2.INTER_CUBIC) - .22) / .62, 0, 1)
C = np.clip(C + .55 * (C - cv2.GaussianBlur(C, (0, 0), 2.2)), 0, 255) / 255
C = C ** .84 * 1.06; g = C @ np.float32([.114, .587, .299]); C = np.clip(g[..., None] + (C - g[..., None]) * 1.14, 0, 1)                                  # the brightening: lifts the mid-tones, a little richer
cv2.imwrite('assets/x900.png', np.dstack([C * 255, A * 255]).astype(np.uint8))
sh = np.zeros((608 * 2, W * 2), np.uint8); q = lambda *p: cv2.fillPoly(sh, [np.int32([(x * 2, y * 2) for x, y in p])], 255); q((296, 412), (380, 428), (470, 436), (520, 438), (640, 404), (780, 376), (858, 400), (864, 407), (780, 410), (640, 432), (540, 450), (470, 452), (330, 434)); q((60, 500), (90, 516), (140, 512), (150, 506), (120, 494))
sh = cv2.GaussianBlur(sh, (0, 0), 13).astype(np.float32) + .6 * cv2.GaussianBlur(sh, (0, 0), 4); sh = cv2.resize(np.clip(sh, 0, 255), (W, 608))[y0:y1]; sh = cv2.resize(sh, sz); cv2.imwrite('assets/x900_shadow.png', np.dstack([np.full(sh.shape + (3,), (40, 26, 38), np.uint8), (np.clip(sh, 0, 255) * .50).astype(np.uint8)])); print(sz)
if __name__ == '__main__':
    import sys
    o = np.full(C.shape, (150, 185, 236), np.float32) ; x = cv2.imread('assets/x900_shadow.png', -1); t = x[..., 3:] / 255.; o = o * (1 - t) + x[..., :3] * t; o = o * (1 - A[..., None]) + C * 255 * A[..., None]; cv2.imwrite(sys.argv[1], o)
