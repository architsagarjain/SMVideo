"""Slices the ChatGPT grids into tiles and keys the flat backgrounds off the portraits.
usage: python3 prep_assets.py IMG_DIR"""
import sys, os, numpy as np, cv2
src, out = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
def tiles(fn, inset=6):
    im = cv2.imread(os.path.join(src, fn)); h, w = im.shape[:2]; r = []
    for j in range(4):
        for i in range(3):
            x0, x1, y0, y1 = w*i//3+inset, w*(i+1)//3-inset, h*j//4+inset, h*(j+1)//4-inset
            r.append(im[y0:y1, x0:x1])
    return r
def key(t):
    f = t.astype(np.float32); h, w = f.shape[:2]
    bg = np.median(np.concatenate([f[:60, :14].reshape(-1, 3), f[:60, -14:].reshape(-1, 3)]), 0)
    lab = cv2.cvtColor(t, cv2.COLOR_BGR2LAB).astype(np.float32); bl = cv2.cvtColor(np.uint8([[bg]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
    d = np.sqrt((((lab-bl)*np.array([.55, 1, 1]))**2).sum(2))
    core = (d < 26).astype(np.uint8); n, lb = cv2.connectedComponents(core)
    edge = set(lb[:h//2, 0]) | set(lb[:h//2, -1]) | set(lb[0]); edge.discard(0)
    big = [k for k in edge if (lb == k).sum() > 300]
    zone = cv2.dilate(np.isin(lb, big).astype(np.uint8), np.ones((91, 91)))      # gaps inside hair, close to the backdrop
    n2, l2, st, _ = cv2.connectedComponentsWithStats((d < 20).astype(np.uint8))
    gaps = np.zeros((h, w), np.uint8)
    for k in range(1, n2):
        m = l2 == k
        if st[k, 4] > 12 and zone[m].mean() > .8 and st[k, 1]+st[k, 3] < h*.86: gaps |= m.astype(np.uint8)
    conn = cv2.dilate((np.isin(lb, big) | (gaps > 0)).astype(np.uint8), np.ones((9, 9))); 
    a = np.clip((d-16)/44, 0, 1); a = np.where(conn > 0, a, 1.0).astype(np.float32)
    fg = np.clip((f-(1-a[..., None])*bg)/np.maximum(a[..., None], .15), 0, 255)
    # despill: take the backdrop's hue out of dark hair near the edge
    L = cv2.cvtColor(np.clip(fg, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); u = bl[1:]-128; u = u/max(np.linalg.norm(u), 1)
    near = cv2.GaussianBlur(cv2.dilate(conn, np.ones((61, 61))).astype(np.float32), (0, 0), 9)*np.clip((135-L[..., 0])/50, 0, 1)
    pr = np.maximum(((L[..., 1:]-128)*u).sum(2), 0)*near
    L[..., 1:] -= (pr[..., None]*u); fg = cv2.cvtColor(np.clip(L, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return np.dstack([fg, a*255]).astype(np.uint8)
n = 0
for fn in ["01b.png", "02.png", "03.png", "04.png"]:
    for t in tiles(fn):
        cv2.imwrite(f"{out}/p{n:02d}.png", key(t)); n += 1
for pre, fns in (("w", ["05.png", "06.png"]), ("f", ["07.png"])):
    k = 0
    for fn in fns:
        for t in tiles(fn): cv2.imwrite(f"{out}/{pre}{k:02d}.jpg", t, [1, 94]); k += 1
import shutil; shutil.copy(os.path.join(src, "08.png"), f"{out}/cut_couple.png")
