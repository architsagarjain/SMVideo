"""Dot-matrix map of the Gulf -> South/South-East Asia region for the 'countries' scene.
Writes video/public/map.json: dots [x, y, country] in a 1080x1350 frame, plus city pins."""
import json, sys, numpy as np, cv2
GEO = sys.argv[1]
W, H = 1080, 1350
LON0, LON1 = 44.0, 112.0
LAT1 = 38.0
S = W / (LON1 - LON0)                 # px per degree (equirectangular)
def proj(lon, lat): return (lon - LON0) * S, (LAT1 - lat) * S + 150
LAT0 = LAT1 - (H - 150) / S
KEEP = {"IND": "india", "NPL": "nepal", "ARE": "uae", "SGP": "singapore"}
feats = json.load(open(GEO))["features"]
polys = []
for f in feats:
    iso = f["properties"].get("ADM0_A3")
    g = f["geometry"]; rings = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for poly in rings:
        ring = np.array(poly[0])
        if ring[:, 0].max() < LON0 - 5 or ring[:, 0].min() > LON1 + 5 or ring[:, 1].max() < LAT0 - 5 or ring[:, 1].min() > LAT1 + 5: continue
        xy = np.array([proj(x, y) for x, y in ring])
        polys.append((KEEP.get(iso, ""), xy))
step = 13
names = ["", "india", "nepal", "uae", "singapore"]
lab = np.zeros((H, W), np.uint8)
for c, xy in sorted(polys, key=lambda t: t[0] != ""):          # highlighted countries drawn last, on top
    cv2.fillPoly(lab, [np.round(xy).astype(np.int32)], 255 if c == "" else names.index(c))
dots = []
for y in np.arange(step / 2, H, step):
    for x in np.arange(step / 2, W, step):
        v = lab[int(y), int(x)]
        if v: dots.append([round(float(x), 1), round(float(y), 1), "" if v == 255 else names[v]])
pins = {k: [round(v, 1) for v in proj(*ll)] for k, ll in
        {"dubai": (55.27, 25.20), "india": (77.2, 22.5), "nepal": (84.1, 28.2), "singapore": (103.82, 1.35)}.items()}
# singapore is too small to hold dots: add a little cluster at its position
sx, sy = pins["singapore"]
for dx, dy in ((0, 0), (step, 0), (0, step), (step, step)):
    dots.append([round(sx + dx - step / 2, 1), round(sy + dy - step / 2, 1), "singapore"])
json.dump({"dots": dots, "pins": pins, "step": step}, open("video/public/map.json", "w"))
from collections import Counter; print(len(dots), Counter(d[2] for d in dots), pins)
