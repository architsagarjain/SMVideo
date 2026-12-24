"""India as real terrain: Terrarium elevation (AWS open data) + NASA Blue Marble colour, clipped to the official boundary. Writes video/public/geo/{h.png,col.jpg,mask.png,meta.json}."""
import json, os, subprocess, cv2, numpy as np
Z = 7; D = '.work/geo/'; n = 2 ** Z; LON, LAT = (67.2, 98.4), (5.6, 38.2)
fx = lambda lo: (lo + 180) / 360 * n; fy = lambda la: (1 - np.log(np.tan(np.radians(la)) + 1 / np.cos(np.radians(la))) / np.pi) / 2 * n
x0, x1, y0, y1 = int(fx(LON[0])), int(fx(LON[1])), int(fy(LAT[1])), int(fy(LAT[0])); jobs = []
for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
        for k, u, e in (('h', f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png', 'png'), ('c', f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/2004-10-01/GoogleMapsCompatible_Level8/{Z}/{y}/{x}.jpg', 'jpg')):
            f = f'{D}{k}_{x}_{y}.{e}'
            if not os.path.exists(f) or os.path.getsize(f) < 200: jobs.append(f'url="{u}"\noutput="{f}"')
if jobs: open(D + 'j.txt', 'w').write('\n'.join(jobs)); subprocess.run(['curl', '-s', '-Z', '--parallel-max', '16', '--retry', '3', '-K', D + 'j.txt'])
def mos(k, e): return np.vstack([np.hstack([cv2.imread(f'{D}{k}_{x}_{y}.{e}') for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)])
h = mos('h', 'png').astype(np.float32); el = h[..., 2] * 256 + h[..., 1] + h[..., 0] / 256 - 32768; c = mos('c', 'jpg'); print(el.shape, c.shape, el.min(), el.max())
px = lambda p: np.stack([(fx(p[:, 0]) - x0) * 256, (fy(p[:, 1]) - y0) * 256], 1)
J = json.load(open('assets/india_official.geojson')); gs = [f['geometry'] for f in J['features']] if 'features' in J else [J.get('geometry', J)]; R = [np.array(p[0]) for g in gs for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'])]
m = np.zeros(el.shape, np.uint8); cv2.fillPoly(m, [np.int32(np.round(px(r) * 16)) for r in R], 255, cv2.LINE_AA, 4)
ax, bx, ay, by = [int(v) for v in ((fx(LON[0]) - x0) * 256, (fx(LON[1]) - x0) * 256, (fy(LAT[1]) - y0) * 256, (fy(LAT[0]) - y0) * 256)]; el, c, m = el[ay:by, ax:bx], c[ay:by, ax:bx], m[ay:by, ax:bx]
el = np.clip(el, 0, 8900); O = 'video/public/geo/'; os.makedirs(O, exist_ok=True); v = (el / 8900 * 65535).astype(np.uint16); cv2.imwrite(O + 'h.png', np.dstack([np.zeros_like(v, np.uint8), (v & 255).astype(np.uint8), (v >> 8).astype(np.uint8)])); cv2.imwrite(O + 'col.jpg', c, [1, 95]); cv2.imwrite(O + 'mask.png', m)
C = {'Delhi': (77.2, 28.6), 'Mumbai': (72.9, 19.1), 'Chennai': (80.2, 13.05), 'Kolkata': (88.3, 22.6), 'Hyderabad': (78.5, 17.4), 'Ahmedabad': (72.6, 23.0), 'Guwahati': (91.7, 26.15), 'Bengaluru': (77.6, 13.0), 'Nagpur': (79.1, 21.15), 'Srinagar': (74.8, 34.1), 'Jamshedpur': (86.2, 22.8), 'Kochi': (76.4, 10.0), 'Jaipur': (75.8, 26.9), 'Lucknow': (80.9, 26.8), 'Vizag': (83.2, 17.8)}
json.dump({'w': c.shape[1], 'h': c.shape[0], 'cities': {k: [round(float((fx(a) - x0) * 256 - ax) / c.shape[1], 4), round(float((fy(b) - y0) * 256 - ay) / c.shape[0], 4)] for k, (a, b) in C.items()}}, open(O + 'meta.json', 'w')); print(c.shape, (m > 0).mean())
S = '/tmp/claude-0/-home-user-SMVideo/f65f48f7-15f8-573f-acdd-656cd7db24a8/scratchpad/express/'; q = c * (m[..., None] / 255.); cv2.imwrite(S + 'geo.jpg', cv2.resize(np.hstack([q, np.dstack([el / 8900 * 255 * (m / 255)] * 3)]), None, fx=.35, fy=.35, interpolation=3))
