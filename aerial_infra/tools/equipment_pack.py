"""Equipment on pure white from the client's own photos: real pixels x BiRefNet mask, stray specks removed,
colour fringe pulled in, centred on a 2000x2000 white canvas (plus a transparent PNG)."""
import glob, os, sys, numpy as np, cv2
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT + "/transparent", exist_ok=True)
src = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob("assets/projects/*/*.jpg") + glob.glob("assets/photos/*.jpg")}
only = dict(a.split("=") for a in sys.argv[2:])          # maskname=outname; default: everything
for m in sorted(glob.glob("assets/masks/*.png")):
    k = os.path.splitext(os.path.basename(m))[0]
    if only and k not in only: continue
    im = np.asarray(Image.open(src[k]).convert("RGB")); a = np.asarray(Image.open(m).convert("L")).copy()
    if k.startswith("1d49v"):                              # orange unit: drop the other booms and the person at the right
        a[:600] = 0; cv2.fillPoly(a, [np.array([(1128, 380), (1200, 380), (1200, 652), (1128, 652)])], 0)
        cv2.fillPoly(a, [np.array([(1140, 692), (1200, 692), (1200, 845), (1140, 845)])], 0)
        cv2.fillPoly(a, [np.array([(1140, 868), (1200, 868), (1200, 1062), (1140, 1066)])], 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 100).astype(np.uint8), connectivity=8)
    big = st[1:, 4].max(); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 0.04 * big])
    a[cv2.dilate(keep.astype(np.uint8), np.ones((5, 5))) == 0] = 0
    al = np.clip((cv2.GaussianBlur(a, (0, 0), 0.8).astype(np.float32) - 95) * 1.65, 0, 255)
    # edge pixels take the colour of the nearest solid interior pixel, so no sky/background fringe is left
    solid = cv2.erode((a > 235).astype(np.uint8), np.ones((3, 3)))
    _, near = cv2.distanceTransformWithLabels(1 - solid, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(solid == 1); lut = np.zeros((near.max() + 1, 3), np.uint8); lut[near[ys, xs]] = im[ys, xs]
    d = cv2.distanceTransform(1 - solid, cv2.DIST_L2, 5)
    rgb = np.where(((d > 0) & (d < 5))[..., None], lut[near], im)
    ys, xs = np.where(al > 20); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    cut = Image.fromarray(np.dstack([rgb, al.astype(np.uint8)])[y0:y1, x0:x1], "RGBA")
    s = 1720 / max(cut.size); cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)
    c = Image.new("RGB", (2000, 2000), "white"); c.paste(cut, ((2000 - cut.width) // 2, (2000 - cut.height) // 2), cut)
    name = only.get(k, k); c.save(f"{OUT}/{name}.jpg", quality=95, subsampling=0); cut.save(f"{OUT}/transparent/{name}.png")
    print(name, f"source {x1-x0}x{y1-y0}")
