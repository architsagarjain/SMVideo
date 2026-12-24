"""Layers for the V3 opening, fleet and ending, cut from the user's plates in assets/wow. All layers keep the plates' own 1122x1402 geometry.
Usage: python3 tools/prep_v3.py [open|end|fleet|hours|safety|growth|stars|people|logo ...]"""
import sys, os, numpy as np, cv2
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
W, H = 1122, 1402; OUT = "video/public/v3"; os.makedirs(OUT, exist_ok=True)
rd = lambda n: cv2.imread(f"assets/wow/{n}.png").astype(np.float32)
def jpg(n, im): cv2.imwrite(f"{OUT}/{n}.jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
def png(n, im, a): cv2.imwrite(f"{OUT}/{n}.png", np.dstack([np.clip(im, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8))
def poly(*ps, blur=0):
    m = np.zeros((H, W), np.uint8)
    for p in ps: cv2.fillPoly(m, [np.round(np.array(p) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    m = m.astype(np.float32) / 255; return cv2.GaussianBlur(m, (0, 0), blur) if blur else m
def dil(m, r): return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2))
def membrane(im, m, grain=1.6, seed=3):
    """Smooth fill of mask m from its border (Laplace), with sensor-like grain so it does not look airbrushed."""
    ys, xs = np.where(m); y0, y1, x0, x1 = max(ys.min() - 2, 0), min(ys.max() + 3, H), max(xs.min() - 2, 0), min(xs.max() + 3, W)
    s, k = im[y0:y1, x0:x1].copy(), m[y0:y1, x0:x1]; h, w = k.shape; idx = -np.ones((h, w), int); idx[k] = np.arange(k.sum()); Y, X = np.where(k); n = len(Y)
    rows, cols, vals, b, diag = [], [], [], np.zeros((n, 3)), np.zeros(n)
    base = cv2.GaussianBlur(s, (0, 0), 1.2)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = Y + dy, X + dx; ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w); diag += ok; i = np.where(ok)[0]; j = idx[yy[i], xx[i]]; inn = j >= 0
        rows += list(i[inn]); cols += list(j[inn]); vals += [-1.] * inn.sum(); q = i[~inn]; b[q] += base[yy[q], xx[q]]
    A = coo_matrix((vals + list(diag), (rows + list(range(n)), cols + list(range(n))))).tocsc()
    s[k] = np.stack([spsolve(A, b[:, c]) for c in range(3)], 1) + np.random.default_rng(seed).normal(0, grain, (n, 1)); o = im.copy(); o[y0:y1, x0:x1] = s; return o
what = sys.argv[1:] or ["open", "end", "fleet", "hours", "safety", "growth", "stars", "people", "logo"]

if "open" in what:
    A, B, Cc = rd("01A"), rd("01B"), rd("01C"); jpg("o_a", A); jpg("o_b", B)
    # light mattes: the neon tubes of each numeral plus their spill, and the matching columns on the wet floor
    neon = ((B[..., 2] > 235) & (B[..., 1] > 170) & (B[..., 0] > 70) & (B[..., 2] - A[..., 2] > 40)).astype(np.float32); neon[960:] = 0; neon[:380] = 0
    sun = poly([(0, 760), (62, 790), (62, 900), (0, 940)]); neon *= 1 - sun
    body = cv2.GaussianBlur(dil(cv2.morphologyEx(neon, cv2.MORPH_OPEN, np.ones((2, 2))), 26), (0, 0), 11)
    lift = poly([(945, 330), (1012, 330), (1012, 455), (935, 470), (805, 860), (835, 950), (930, 1060), (505, 1060), (600, 935), (700, 930), (708, 850), (900, 440)], blur=3)
    X = [0, 300, 546, 826, W]
    for i in range(4):
        col = poly([(X[i], 0), (X[i + 1], 0), (X[i + 1], H), (X[i], H)], blur=5)
        if i == 2: col = np.maximum(col * 1, 0)
        fl = np.zeros((H, W), np.float32); fl[1045:] = 1; fl = cv2.GaussianBlur(fl, (0, 0), 6) * .85
        a = np.maximum(body * (1 - .0 * lift), fl) * col; png(f"o_d{i}", B, a)
    # wrench turn: the forearm, glove and spanner rotate about the bolt; the field dies out smoothly into sky and shoulder
    piv = np.array([962., 850.]); arm = poly([(120, 330), (330, 330), (480, 400), (660, 560), (700, 660), (900, 730), (965, 790), (965, 905), (860, 905), (680, 790), (560, 840), (330, 700), (230, 610), (120, 520)])
    w = cv2.GaussianBlur(dil(arm, 18), (0, 0), 38); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); w *= np.clip((xx - 60) / 260, 0, 1) * np.clip((1010 - xx) / 60, 0, 1)
    big = cv2.resize(Cc, None, fx=1, fy=1)
    for k in range(56):                                       # one picture per output frame at the slowed-down speed
        p = min(1, k * .75 / 40); p = p * p * (3 - 2 * p); th = np.deg2rad(3.2 - 7.2 * p) * w; c, s = np.cos(th), np.sin(th); dx, dy = xx - piv[0], yy - piv[1]
        fr = cv2.remap(big, (piv[0] + c * dx - s * dy).astype(np.float32), (piv[1] + s * dx + c * dy).astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(f"{OUT}/w_{k:02d}.jpg", np.clip(fr, 0, 255), [cv2.IMWRITE_JPEG_QUALITY, 93])

if "end" in what:
    A, B = rd("08A"), rd("08B")
    k = np.float32([[1, 0, 0], [0, 1, -1.2]]); B = cv2.warpAffine(B, k, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    zoom = lambda ps, ox, oy, z: [(x / z + ox, y / z + oy) for x, y in ps]
    old7 = poly(zoom([(35, 530), (585, 412), (612, 460), (608, 602), (315, 1332), (130, 1355), (86, 1305), (350, 650), (75, 730), (32, 684)], 740, 300, 3))
    basket = poly([(880, 640), (893, 640), (900, 643), (922, 640), (934, 643), (944, 668), (956, 668), (956, 718), (935, 722), (960, 780), (1010, 900), (980, 900), (915, 722), (880, 716)])
    cab = poly([(824, 146), (845, 158), (856, 158), (862, 330), (864, 395), (905, 450), (905, 470), (780, 470), (780, 455), (828, 390), (826, 330)])
    speck = poly([(840, 560), (890, 560), (890, 648), (881, 662), (879, 740), (840, 740)]) > .3; mA = (((dil(old7, 34) > .3) | (dil(cab, 3) > .3)) & (dil(basket, 2) < .3)) | speck; cleanA = membrane(A, mA)
    st = B - cv2.GaussianBlur(B, (0, 0), 3); sel = mA & (np.mgrid[0:H, 0:W][0] < 600) & (dil(cab, 6) < .3); cleanA[sel] += np.clip(st, 0, 255)[sel]
    cabB = poly([(828, 134), (846, 146), (856, 150), (860, 318), (862, 392), (826, 392), (828, 318)]); cleanB = membrane(B, dil(cabB, 2) > .3)
    # keep the jib head itself
    head = poly([(820, 90), (900, 90), (900, 160), (858, 148), (846, 140), (826, 136)]) > .5; cleanA[head] = A[head]; cleanB[head] = B[head]
    jpg("e_a", cleanA); jpg("e_b", cleanB)
    # the numeral, as it finally stands. Rebuild the corner that the basket hides, so it can hang free
    s = B.copy()
    for y in range(664, 714): s[y, 884:899] = B[715 + (y - 664) % 9, 884:899]
    s[662:675, 880:897] = B[662:675, 858:875]
    seven = poly([(720, 664), (896, 664), (897, 726), (790, 978), (790.5, 1048), (778, 1048), (778, 1088), (727, 1088), (727, 1048), (725, 1048), (725, 974), (765, 889), (828, 735), (771, 735), (770.5, 749), (717, 749), (716, 675)])
    core = poly([(727, 1049), (778, 1049), (778, 1088), (727, 1088)]); legs = poly([(729, 1048), (741, 1048), (741, 1088), (729, 1088)], [(765, 1048), (777, 1048), (777, 1088), (765, 1088)], [(727, 1048), (778, 1048), (778, 1054), (727, 1054)])
    al = np.where(core > .1, legs, cv2.GaussianBlur(seven, (0, 0), .6)); cr = (slice(560, 1200), slice(600, 1010))
    png("e_7", s[cr], al[cr])
    tube = ((s[..., 2] > 238) & (s[..., 1] > 170)).astype(np.float32) * (seven > .5); g = sum(cv2.GaussianBlur(tube, (0, 0), r) * f for r, f in ((4, .7), (12, 1.0), (34, 1.3))) * (1 - .75 * al)
    png("e_7glow", np.full((H, W, 3), (40, 140, 255), np.float32)[cr], np.clip(g, 0, .85)[cr])
    # hook block and basket: matte by difference from the filled sky
    d = np.abs(B - cleanB).max(2); hk = np.clip((d - 14) / 40, 0, 1) * (poly([(828, 318), (860, 318), (860, 388), (828, 388)]) > .5); png("e_hook", B[300:400, 800:890], hk[300:400, 800:890])
    bgk = membrane(A, (dil(basket, 5) > .3) | (dil(old7, 34) > .3) | speck); d = np.abs(A - bgk).max(2); bk = np.clip((d - 10) / 32, 0, 1) * (basket > .5) * (speck < .5); png("e_basket", A[620:920, 860:1030], bk[620:920, 860:1030])
    fl = poly([(700, 1085), (812, 1085), (850, H), (668, H)], blur=16); png("e_floor", B, fl * (np.mgrid[0:H, 0:W][0] > 1070))

if "fleet" in what:
    A, B = rd("03A"), rd("03B"); m = cv2.imread("assets/masks/03B.png", 0).astype(np.float32) / 255
    if m.shape != (H, W): m = cv2.resize(m, (W, H))
    m[:470] = 0; m[1035:] = 0
    jpg("f_a", A); jpg("f_b", B)
    b = [[(-9, 0), (-9, H)], [(205, 0), (205, 560), (300, 985), (290, H)], [(445, 0), (482, 880), (440, 1020), (430, H)], [(685, 0), (648, 880), (690, 1020), (700, H)], [(925, 0), (925, 560), (830, 985), (840, H)], [(W + 9, 0), (W + 9, H)]]
    floor = np.clip((np.mgrid[0:H, 0:W][0] - 950) / 70., 0, 1)
    for i in range(5):
        col = poly(b[i] + b[i + 1][::-1], blur=5); png(f"f_m{i}", B, np.maximum(m, floor * .9) * col)
    png("f_mach", B, m)
    # door leaves without the machines in front of them
    mm = (dil((m > .15).astype(np.float32), 11) > .5) | (dil(poly([(505, 470), (615, 470), (615, 560), (505, 560)]), 2) > .5); D = membrane(A, mm & (np.mgrid[0:H, 0:W][0] < 960), 1.2); jpg("f_door", D[384:930, 195:930])
if "hours" in what:
    A, B = rd("04A"), rd("04B"); m = cv2.resize(cv2.imread("assets/masks/04B.png", 0), (W, H)).astype(np.float32) / 255; jpg("h_a", A); jpg("h_b", B)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = 498.5, 371.; m[yy > 985] = 0
    hole = dil((m > .1).astype(np.float32), 5) > .5
    # the sky without lift and without stars: only its slow gradient. The stars are what is left over
    op = cv2.morphologyEx(np.where(hole[..., None], 0, B).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))).astype(np.float32)
    val = 1 - cv2.dilate(hole.astype(np.float32), np.ones((13, 13))); k = lambda z, r: cv2.GaussianBlur(z, (0, 0), r)
    wide = k(op * val[..., None], 60) / np.maximum(k(val, 60), 1e-4)[..., None]; near = k(op * val[..., None], 30); nv = k(val, 30)[..., None]; base = near + wide * (1 - nv)
    tr = np.clip((B - op - 7) * 1.12, 0, 255); tr[cv2.dilate(hole.astype(np.uint8), np.ones((9, 9))) > 0] = 0; ok = ((cv2.dilate(hole.astype(np.uint8), np.ones((9, 9))) == 0) & (yy < 930)).astype(np.float32)
    # unroll about the pole, fill the angles hidden by lift and horizon from the same circle elsewhere, roll back onto a larger square
    R, N = 1180, 7200; r, t = np.mgrid[0:R, 0:N].astype(np.float32); t = t * 2 * np.pi / N; mx, my = (cx + r * np.cos(t)).astype(np.float32), (cy + r * np.sin(t)).astype(np.float32)
    P = cv2.remap(tr, mx, my, cv2.INTER_LINEAR, borderValue=0); Q = cv2.remap(ok, mx, my, cv2.INTER_NEAREST, borderValue=0) > .5
    for i in range(R):
        g = np.where(Q[i])[0]
        if i >= 560: P[i] = np.roll(P[i - 290], 2300, 0); continue               # beyond the frame: rings borrowed from further in
        if len(g) < 40: continue
        miss = np.where(~Q[i])[0]
        if not len(miss): continue
        # longest visible arc on this circle, repeated through the gap
        brk = np.where(np.diff(np.concatenate([g, g + N])) > 1)[0]; ext = np.concatenate([g, g + N]); st = np.concatenate([[0], brk + 1]); en = np.concatenate([brk, [len(ext) - 1]]); j = np.argmax(en - st); arc = ext[st[j]:en[j] + 1][:N]
        off = (miss - (arc[-1] + 1)) % N; P[i, miss] = P[i, arc[off % len(arc)] % N]
    Z = 1000; v, u = np.mgrid[-Z:Z, -Z:Z].astype(np.float32); rr = np.hypot(u, v); th = np.mod(np.arctan2(v, u), 2 * np.pi) * N / (2 * np.pi)
    S = cv2.remap(np.concatenate([P, P[:, :2]], 1), np.minimum(th, N).astype(np.float32), np.minimum(rr, R - 1).astype(np.float32), cv2.INTER_LINEAR); jpg("h_stars", S)
    fade = np.clip((yy - 930) / 50, 0, 1)[..., None]; jpg("h_sky", base * (1 - fade) + B * fade)
    lift = cv2.GaussianBlur(m, (0, 0), .5); png("h_lift", B, np.maximum(lift, np.clip((yy - 930) / 50, 0, 1)))

if "safety" in what:
    import json
    H5 = rd("05B")[355:1000, 315:855]; hsv = cv2.cvtColor(H5.astype(np.uint8), cv2.COLOR_BGR2HSV); q = ((hsv[..., 2] > 95) & (hsv[..., 0] > 12) & (hsv[..., 0] < 38) & (hsv[..., 1] > 110)).astype(np.uint8)
    n, lab, st, ce = cv2.connectedComponentsWithStats(cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((9, 9)))); c = 1 + np.argmax(st[1:, 4]); q = (lab == c).astype(np.uint8)
    cn = max(cv2.findContours(q, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); q = np.zeros_like(q); cv2.fillPoly(q, [cv2.convexHull(cn)], 1); q = cv2.GaussianBlur(cv2.erode(q, np.ones((5, 5))).astype(np.float32), (0, 0), 1.2)
    lum = H5.max(2) / 255.; g = np.clip(lum ** 1.15 * 252, 0, 255); hi = np.clip((H5[..., 0] - 120) / 110, 0, 1); white = np.stack([g * 1.0, g * .985, g * .975], 2) * (.93 + .07 * hi[..., None])
    pad = 60; hh, ww = q.shape; al = np.zeros((hh + 2 * pad, ww + 2 * pad), np.float32); al[pad:-pad, pad:-pad] = q
    sh = np.zeros_like(al); sh[26:, 14:] = al[:-26, :-14]; sh = cv2.GaussianBlur(sh, (0, 0), 20) * .72
    for nme, im in (("yellow", H5), ("white", white)):
        full = np.zeros(al.shape + (3,), np.float32); full[pad:-pad, pad:-pad] = im; a = al + sh * (1 - al); rgb = (full * al[..., None] + np.array([26, 10, 2.]) * (sh * (1 - al))[..., None]) / np.maximum(a, 1e-3)[..., None]
        sp = cv2.resize(np.dstack([np.clip(rgb, 0, 255), a * 255]), None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA); cv2.imwrite(f"{OUT}/s_{nme}.png", sp.astype(np.uint8))
    print("sprite", sp.shape, "helmet box", ww, hh)
    # exactly 200 helmets: an evenly spaced yellow rim, then a brick pattern inside, with the spacing solved until the total is 200
    def shield(k=400):
        f = lambda a, b, c, n: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in np.linspace(0, 1, n, endpoint=False)]
        r = f((0, 0), (190, 100), (372, 104), 80) + f((372, 104), (420, 560), (0, 850), 240); l = [(-x, y) for x, y in r[::-1]]; return np.array(r + [(0, 850)] + l[:-1], np.float32)
    P = shield(); d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[P, P[:1]], axis=0).T))]; per = d[-1]; best = None
    chk = np.array([(-190, 330), (-52, 480), (212, 170)], np.float32)
    def seg(p, a, b): t = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1); return np.hypot(*(p - a - t * (b - a)))
    for w in np.arange(40, 62, .25):
        for ph in np.linspace(0, 1, 9)[:-1]:
            k = int(round(per / (w * 1.02))); k -= k % 2; s = np.arange(k) * per / k; rim = np.stack([np.interp(s, d, np.r_[P[:, 0], P[0, 0]]), np.interp(s, d, np.r_[P[:, 1], P[0, 1]])], 1); ins = []
            for j, y in enumerate(np.arange(ph * w, 850, w * 1.02)):
                for x in np.arange(-10, 10.5) * w * 1.04 + (w * .52 if j % 2 else 0):
                    if cv2.pointPolygonTest(P.reshape(-1, 1, 2), (float(x), float(y)), True) > w * .84: ins.append((x, y))
            if len(rim) + len(ins) == 200 and (best is None or w > best[0]): best = (w, rim, np.array(ins))
    w, rim, ins = best; pts = [(x, y, 1) for x, y in rim] + [(x, y, int(min(seg(np.array((x, y)), chk[0], chk[1]), seg(np.array((x, y)), chk[1], chk[2])) < w * .8)) for x, y in ins]
    start = min((p for p in pts if p[2] and abs(p[0]) < 260 and 200 < p[1] < 560), key=lambda p: np.hypot(p[0] + 52, p[1] - 480)); pts.sort(key=lambda p: np.hypot(p[0] - start[0], p[1] - start[1]))
    json.dump({"w": round(float(w), 2), "pts": [[round(float(x), 1), round(float(y), 1), c] for x, y, c in pts]}, open("video/src/v3/shield.json", "w")); print("helmets", len(pts), "yellow", sum(p[2] for p in pts), "w", w)
if "growth" in what:
    B, A = rd("02B"), rd("02A"); jpg("g_b", B)
    T = [(48, 152, 694), (190, 304, 598), (341, 472, 502), (507, 649, 403), (676, 866, 238)]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hsv = cv2.cvtColor(B.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    # the lift stands in front of the gold tower: its cage and jib are told apart by being grey, not gold
    cage = poly([(766, 334), (856, 334), (858, 414), (812, 418), (766, 410)]); jib = poly([(805, 405), (860, 405), (900, 520), (1010, 800), (1056, 870), (1050, 945), (1122, 1060), (780, 1060), (870, 962), (940, 960), (950, 930), (1000, 910), (965, 780), (890, 590), (842, 440)])
    grey = np.clip((150 - hsv[..., 1]) / 45, 0, 1) * np.clip((hsv[..., 2] - 20) / 30, 0, 1); front = np.maximum(cage * np.maximum(grey, ((hsv[..., 2] < 95) & (hsv[..., 1] < 140)) * 1.), jib * np.where(yy < 790, np.maximum(grey, cv2.GaussianBlur(cv2.erode(jib, np.ones((3, 27))), (0, 0), 1)), 1)); front = np.maximum(front, poly([(772, 404), (850, 404), (850, 412), (812, 416), (776, 409)]))
    front = cv2.GaussianBlur(front.astype(np.float32), (0, 0), .5)
    # ground without towers: the empty plate shifted so sun and horizon coincide, its own lift taken out first
    a2 = membrane(A, dil(poly([(676, 380), (770, 380), (775, 460), (850, 600), (945, 830), (985, 880), (975, 945), (1085, 1040), (730, 1040), (815, 935), (885, 930), (895, 905), (930, 895), (890, 780), (810, 600), (750, 465), (676, 465)]), 7) > .3)
    a2 = cv2.warpAffine(a2, np.float32([[1, 0, 41], [0, 1, 19]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((H, W), np.float32)
    for x0, x1, y0 in T[:4]: m[y0 - 6:1026, x0 - 5:x1 + 5] = 1
    m[205:1026, 640:905] = 1; hard = m > .5
    # match tone at low frequency along the seam, then feather
    ring = (1 - m) * (yy < 1020); q = lambda z, s: cv2.GaussianBlur(z, (0, 0), s); w1 = q(ring, 45)[..., None] + 1e-3; corr = q((B - a2) * ring[..., None], 45) / w1
    soft = np.clip(q(dil(m, 5), 5), 0, 1)[..., None]; G = B * (1 - soft) + (a2 + corr) * soft
    fl = np.zeros((H, W), np.float32)
    for x0, x1, y0 in T: fl[1026:, x0:x1] = 1
    fl = q(fl, 14) * np.clip((yy - 1016) / 14, 0, 1); calm = q(B, 30) * .72; Gf = G * (1 - fl[..., None] * .75) + calm * fl[..., None] * .75
    f3 = front[..., None]; jpg("g_a", Gf * (1 - f3) + B * f3); 
    for i, (x0, x1, y0) in enumerate(T): d = np.abs(B - Gf).max(2); cp = np.clip((d - 34) / 40, 0, 1); cp[:, :x0] = 0; cp[:, x1:] = 0; print(i, y0); png(f"g_c{i}", B[y0:y0 + 34, x0:x1], cp[y0:y0 + 34, x0:x1])
if "stars" in what: jpg("r_a", rd("07A")); jpg("r_b", rd("07B"))
if "people" in what:
    P = rd("06A"); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); bl = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
    lum = P.mean(2, keepdims=True); jpg("p_0", (P * .35 + lum * .65) * np.array([.17, .11, .07]) + np.array([14, 5, 1.]))      # the same stage with the power off
    five, plus = bl((xx > 70) & (xx < 355) & (yy > 575), 20), bl((xx > 355) & (xx < 540) & (yy > 660), 20)
    top = np.clip((640 - yy) / 260, 0, 1) * bl((xx > 105) & (xx < 1015), 14); inner = bl(np.abs(xx - 552) < 300, 60)
    for n, m in (("five", five), ("plus", plus), ("in", top * inner), ("out", top * (1 - inner)), ("lamps", bl((xx < 88) & (yy > 240), 9) * (1 - five) + bl((xx > 1020) & (yy > 240), 12))): png("p_" + n, P, np.clip(m, 0, 1))
    jpg("p_1", P)
if "logo" in what:
    G = cv2.imread("assets/logo.png").astype(np.float32); a = 1 - G.min(2) / 255; a[a < .02] = 0; col = np.clip((G - (1 - a[..., None]) * 255) / np.maximum(a, 1e-3)[..., None], 0, 255)
    n, lab, st, ce = cv2.connectedComponentsWithStats((a > .12).astype(np.uint8)); yy, xx = np.mgrid[0:1350, 0:1080]; rr = np.hypot(xx - 534, yy - 597); lay = {k: np.zeros(a.shape, np.float32) for k in ("ring", "mark", "gem", "name", "sub")}
    for i in range(1, n):
        q = lab == i; x, y, w, h, ar = st[i]
        k = "sub" if y > 935 else "name" if y > 840 else "ring" if ar > 300 and np.percentile(rr[q], 5) > 196 and w > 150 else "gem" if 530 < x < 545 and 430 < y < 445 and w < 80 else "mark"; lay[k][q] = 1
    left = np.ones(a.shape, bool)
    for k, m in lay.items(): m = (cv2.dilate(m, np.ones((5, 5))) > 0) & left; left &= ~m; cv2.imwrite(f"{OUT}/l_{k}.png", np.dstack([col, a * m * 255]).astype(np.uint8)); print(k, int(m.sum()))
    print("lost", float((a * left).sum()))
print("ok", what)
