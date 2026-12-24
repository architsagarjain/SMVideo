"""V2 assets: country highlight layers registered to the clay relief map, employee cut-out, plates and machines at render size.
python3 tools/prep_v2.py COUNTRIES_GEOJSON [map|people|kit ...]"""
import json, os, shutil, sys, numpy as np, cv2
from PIL import Image
from scipy.interpolate import RBFInterpolator
OUT = "video/public/v2"; os.makedirs(OUT, exist_ok=True)
what = sys.argv[2:] or ["map", "people", "kit", "props"]

if "map" in what:
    # coast landmarks: lon, lat -> pixel on assets/plates/map.png. The plate is an artwork, so it needs a local warp.
    P = np.array([(77.55,8.08,529,801),(80.6,5.92,567,827),(68.97,22.24,443,657),(70.9,20.75,458,665),(72.8,19.0,482,697),(74.8,12.9,505,757),
                  (80.3,13.1,556,752),(82.3,16.7,562,710),(86.9,20.7,606,668),(89,21.7,632,645),(91.8,22.4,657,634),(66.9,24.8,418,614),(61.6,25.1,372,611),
                  (56.4,26.4,327,601),(59.8,22.5,364,641),(51.3,26.1,283,608),(48,30,254,560),(45,12.7,220,735),(104.0,1.3,803,878),(100.3,6,762,815),
                  (94.3,16,706,716),(109.3,11.5,857,760),(104.8,8.6,811,795),(95.3,5.6,704,823),(105.8,-5.8,810,956)], float)
    warp = RBFInterpolator(P[:, :2], P[:, 2:], kernel="thin_plate_spline", smoothing=1.0)
    print("landmark residual px", np.abs(warp(P[:, :2]) - P[:, 2:]).max(0).round(1))
    plate = cv2.imread("assets/plates/map.png"); k = 2; h, w = plate.shape[:2]
    big = cv2.resize(plate, (w * k, h * k), interpolation=cv2.INTER_LANCZOS4)
    land = cv2.GaussianBlur((big.min(2) > 118).astype(np.float32), (0, 0), 1.2)
    # inner lakes of shadow in the relief belong to the land
    land = np.maximum(land, cv2.morphologyEx((land > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9))).astype(np.float32))
    lum = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY).astype(np.float32) / 226.0
    pins = {}
    # every neighbour is rasterised too, so coast pixels the warp misses go to the nearest country and never to the wrong one
    owner = np.zeros((h * k, w * k), np.uint8); ids = {"India": 1, "Nepal": 2, "United Arab Emirates": 3}
    feats = json.load(open(sys.argv[1]))["features"]
    for f in sorted(feats, key=lambda f: f["properties"]["ADMIN"] in ids):
        n = f["properties"]["ADMIN"]; g = f["geometry"]
        for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            r = np.array(p[0], float)[:, :2]
            if len(r) < 40 or r[:, 0].max() < 40 or r[:, 0].min() > 110 or r[:, 1].max() < 0 or r[:, 1].min() > 50: continue
            cv2.fillPoly(owner, [np.round(warp(r) * k).astype(np.int32)], ids.get(n, 9))
    free = (owner == 0).astype(np.uint8); dist, near = cv2.distanceTransformWithLabels(free, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(owner > 0); lut = np.zeros(near.max() + 1, np.uint8); lut[near[ys, xs]] = owner[ys, xs]
    owner = np.where((owner == 0) & (dist < 34), lut[near], owner)
    for i, key in ((1, "india"), (2, "nepal"), (3, "uae")):
        m = (owner == i).astype(np.uint8)
        other = cv2.dilate(((owner != i) & (owner > 0)).astype(np.uint8), np.ones((5, 5)))      # hairline of white clay at shared borders
        a = cv2.GaussianBlur((m & (1 - other)).astype(np.float32), (0, 0), 1.1) * land
        tint = np.array([21, 203, 247], np.float32)                     # safety yellow, BGR
        rgb = np.clip(tint * np.clip(lum, 0, 1.1)[..., None] ** 1.5, 0, 255)
        cv2.imwrite(f"{OUT}/map_{key}.png", np.dstack([rgb, a * 255]).astype(np.uint8)); print(key, int((a > .5).sum()))
    for n, ll in dict(india=(77.2, 28.6), nepal=(85.3, 27.7), dubai=(55.3, 25.2), singapore=(103.8, 1.35)).items():
        pins[n] = [round(float(v), 1) for v in warp(np.array([ll]))[0]]
    json.dump(pins, open(f"{OUT}/map_pins.json", "w")); print(pins)
    cv2.imwrite(f"{OUT}/map.jpg", big, [cv2.IMWRITE_JPEG_QUALITY, 93])

if "people" in what:
    k = "1VM5Bn2xATD3KoMtw7k37eByfk0alljG8"
    im = cv2.imread(f"assets/projects/employee/{k}.jpg"); a = cv2.imread(f"assets/masks/{k}.png", 0)
    # the photo shows another company's mark on helmet and jacket: retouched out, clients are to stay private
    m = np.zeros(a.shape, np.uint8)
    cv2.circle(m, (349, 100), 14, 255, -1); cv2.circle(m, (397, 305), 24, 255, -1)
    im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
    solid = cv2.erode((a > 235).astype(np.uint8), np.ones((3, 3)))
    _, near = cv2.distanceTransformWithLabels(1 - solid, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(solid == 1); lut = np.zeros((near.max() + 1, 3), np.uint8); lut[near[ys, xs]] = im[ys, xs]
    d = cv2.distanceTransform(1 - solid, cv2.DIST_L2, 5)
    im = np.where(((d > 0) & (d < 5))[..., None], lut[near], im).astype(np.uint8)
    al = np.clip((cv2.GaussianBlur(a, (0, 0), .7).astype(np.float32) - 90) * 1.6, 0, 255).astype(np.uint8)
    ys, xs = np.where(al > 20); im, al = (v[ys.min():ys.max() + 1, xs.min():xs.max() + 1] for v in (im, al))
    s = 2.4; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); al = cv2.resize(al, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    b = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.35, b, -0.35, 0)
    cv2.imwrite(f"{OUT}/person.png", np.dstack([im, al])); print("person", im.shape)

if "kit" in what:
    for n in "intro growth fleet_studio hours projects_wall shield people thankyou stars texture_dark texture_light".split():
        Image.open(f"assets/plates/{n}.png").save(f"{OUT}/{n}.jpg", quality=94)
    for f in os.listdir("equipment_white_bg/transparent"):
        im = Image.open(f"equipment_white_bg/transparent/{f}"); im.thumbnail((1400, 1400), Image.LANCZOS); im.save(f"{OUT}/{f}"); print(f, im.size)
    for fam, ws in (("sofia-sans-extra-condensed", (800, 900)), ("sofia-sans", (500, 700))):
        for w in ws: shutil.copy(f"video/node_modules/@fontsource/{fam}/files/{fam}-latin-{w}-normal.woff2", "video/public/fonts/")

if "props" in what:
    def cut(name, lim):
        im = cv2.imread(f"assets/plates/{name}.png"); bg = cv2.GaussianBlur(im, (0, 0), 60) if False else np.median(im[:200], (0, 1))
        m = (np.abs(im.astype(int) - bg).max(2) > 52).astype(np.uint8); m[lim[1]:] = 0; m[:lim[0]] = 0
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cs = sorted([c for c in cs if cv2.contourArea(c) > 3000], key=lambda c: cv2.boundingRect(c)[0]); out = []
        for c in cs:
            a = np.zeros(m.shape, np.uint8); cv2.drawContours(a, [c], -1, 255, -1); a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), .9)
            x, y, w, h = cv2.boundingRect(c); x, y, w, h = x - 3, y - 3, w + 6, h + 6
            out.append(np.dstack([im, a])[y:y + h, x:x + w])
        return out
    sh = max(cut("shield", (290, 1036)), key=lambda i: i.size); cv2.imwrite(f"{OUT}/shield_cut.png", sh); print("shield", sh.shape)
    for i, st in enumerate(cut("stars", (560, 820))): cv2.imwrite(f"{OUT}/star{i}.png", st); print("star", i, st.shape)
    T = {"p1": "photos/img5", "p2": "projects/chennai/17iB7", "p3": "projects/datacentre/1_54", "p4": "projects/navimumbai/1QfW", "p5": "projects/outletmall/11CL",
         "p6": "projects/varanasi/1hqv", "p7": "projects/top/1K9S"}
    import glob
    for k, v in T.items():
        im = Image.open(glob.glob(f"assets/{v}*")[0]).convert("RGB"); im.thumbnail((1200, 1600), Image.LANCZOS); im.save(f"{OUT}/{k}.jpg", quality=91); print(k, im.size)

if "clean" in what:
    # AI-cleaned machines on near-white: white paint on white needs the learned mask; whiteness only trims background left inside railings
    os.makedirs("assets/equipment_clean/transparent", exist_ok=True)
    for f in sorted(os.listdir("assets/equipment_clean")):
        if not f.endswith(".png"): continue
        im = cv2.imread(f"assets/equipment_clean/{f}"); a = cv2.imread(f"assets/masks/{f}", 0).astype(np.float32)
        al = np.clip((cv2.GaussianBlur(a, (0, 0), .6) - 80) * 1.5, 0, 255)
        solid = cv2.erode((al > 245).astype(np.uint8), np.ones((3, 3)))
        _, near = cv2.distanceTransformWithLabels(1 - solid, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.where(solid == 1); lut = np.zeros((near.max() + 1, 3), np.uint8); lut[near[ys, xs]] = im[ys, xs]
        d = cv2.distanceTransform(1 - solid, cv2.DIST_L2, 5); im = np.where(((d > 0) & (d < 3) & (im.min(2) > 200))[..., None], lut[near], im).astype(np.uint8)
        ys, xs = np.where(al > 20); o = np.dstack([im, al.astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        cv2.imwrite(f"assets/equipment_clean/transparent/{f}", o); cv2.imwrite(f"{OUT}/c_{f}", o); print(f, o.shape)
