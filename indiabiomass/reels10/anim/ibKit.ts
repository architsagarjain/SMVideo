import { rng, type Ctx, type Env, type P } from "./core";
import { clamp, lerp, mix, smooth } from "./gallery";
import archivo from "../../assets/fonts/Archivo.ttf";

// IndiaBiomass flat-vector kit. MEDIUM: pen-tool paths in a vector app, one flat fill per closed
// path, edges only where fills meet, long shadows as separate ramped shapes, a raster grain brush on
// the shade sides. LIGHT: a low sun off-frame upper LEFT, so shade sides face right and shadows fall right.

// ---------------------------------------------------------------- font (registered once, page waits on it)
(() => {
  const g = globalThis as unknown as { FontFace?: new (f: string, s: ArrayBuffer, d?: Record<string, string>) => { load(): Promise<unknown> }; document?: { fonts: { add(f: unknown): void } } };
  if (!g.FontFace || !g.document) return;
  const bin = atob(archivo.data), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  const face = new g.FontFace("Archivo", u8.buffer, { weight: "100 900", style: "normal" }); g.document.fonts.add(face); void face.load();
})();

export const K = {
  forest: "#07412A", forest2: "#0E5A3A", leaf: "#2F7D4F", leafL: "#4E9A5E", paddy: "#6DB35C", paddyL: "#93C977", paddyD: "#4F9A4A",
  harvest: "#E8B04B", harvestD: "#C98F2E", straw: "#E6C57C", strawD: "#C9A256", strawL: "#F2DBA3", stubble: "#D9B868", stubbleD: "#C29C4C",
  paper: "#F7F6F2", sky: "#CDE6EC", skyL: "#E6F2EE", charcoal: "#22302A", charcoalL: "#3A4A43",
  skin: "#B97A4E", skinD: "#9C623B", skinL: "#C98C5E", turban: "#F4F0E4", turbanD: "#DED6C2", beard: "#EFECE4", beardD: "#D9D4C8",
  kurta: "#7FA8C9", kurtaD: "#6890B3", pyjama: "#EDE8DC", pyjamaD: "#D6CFBE", hair: "#1E1A18",
  tee: "#0E5A3A", teeD: "#07412A", jeans: "#3E5A7A", jeansD: "#304860",
  kidTee: "#E8B04B", kidTeeD: "#C98F2E", kidShort: "#2F5E8C",
  brick: "#C7704B", brickD: "#A85A3A", wall: "#EBD9B8", wallD: "#D6C098", roof: "#8E4A32",
  fireY: "#FFD66B", fireO: "#F5A623", fireR: "#E8562F", smoke: "#9A978D", smokeL: "#B8B5AA", smog: "#BDB9AC",
  metal: "#A7B3AE", metalD: "#83918B", red: "#D64B3A", diya: "#C86A3A",
};

// ---------------------------------------------------------------- path primitives (all fills, no strokes)
export const poly = (c: Ctx, pts: P[]) => { c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); };
export const spoly = (c: Ctx, pts: P[], per = 8) => poly(c, smooth(pts, true, per));
export const rr = (c: Ctx, x: number, y: number, w: number, h: number, r: number | number[]) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
export const circ = (c: Ctx, x: number, y: number, r: number) => { c.beginPath(); c.arc(x, y, Math.max(0.01, r), 0, Math.PI * 2); };
export const ell = (c: Ctx, x: number, y: number, rx: number, ry: number, rot = 0) => { c.beginPath(); c.ellipse(x, y, Math.max(0.01, rx), Math.max(0.01, ry), rot, 0, Math.PI * 2); };
export const fill = (c: Ctx, col: string | CanvasGradient | CanvasPattern) => { c.fillStyle = col; c.fill(); };
export const capsule = (c: Ctx, a: P, b: P, r: number) => {
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]); c.beginPath();
  c.arc(a[0], a[1], r, ang + Math.PI / 2, ang + Math.PI * 1.5); c.arc(b[0], b[1], r, ang - Math.PI / 2, ang + Math.PI / 2); c.closePath();
};
/** a band along a polyline (flat ribbon, round ends) */
export const ribbon = (c: Ctx, pts: P[], w: number, col: string) => { c.save(); c.strokeStyle = col; c.lineWidth = w; c.lineCap = "round"; c.lineJoin = "round"; c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke(); c.restore(); };

// ---------------------------------------------------------------- easing
export const ease = { out: (t: number) => 1 - Math.pow(1 - clamp(t), 3), in: (t: number) => Math.pow(clamp(t), 3), io: (t: number) => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }, back: (t: number) => { t = clamp(t); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); } };
export const ramp = (f: number, a: number, b: number) => clamp((f - a) / (b - a));
export const wob = (f: number, sp: number, ph = 0) => Math.sin(f * sp + ph);

// ---------------------------------------------------------------- grain brush and long shadows
const grainTile = (env: Env) => {
  const key = `ib:grain:${env.scale}`; let L = env.cache.get(key) as { canvas: CanvasImageSource } | undefined; if (L) return L.canvas;
  const n = Math.round(220 * env.scale), lay = env.canvas(n, n), img = lay.ctx.createImageData(n, n), d = img.data, r = rng(4242);
  for (let i = 0; i < n * n; i++) { if (r() < 0.3) { d[i * 4] = 7; d[i * 4 + 1] = 40; d[i * 4 + 2] = 26; d[i * 4 + 3] = Math.round(70 + r() * 150); } }
  lay.ctx.putImageData(img, 0, 0); env.cache.set(key, lay); return lay.canvas;
};
/** grain over the CURRENT path, ramped from nothing at (x0,y0) to `k` at (x1,y1): the shade side */
export const grain = (c: Ctx, env: Env, k: number, x0: number, y0: number, x1: number, y1: number) => {
  c.save(); c.clip();
  const pat = c.createPattern(grainTile(env) as CanvasImageSource, "repeat")!; const m = c.getTransform(); pat.setTransform(new DOMMatrix([1 / m.a, 0, 0, 1 / m.d, -m.e / m.a, -m.f / m.d]).scale(1 / env.scale));
  c.globalAlpha = k; c.fillStyle = pat; c.fillRect(Math.min(x0, x1) - 2000, Math.min(y0, y1) - 2000, 6000, 6000);
  c.globalCompositeOperation = "destination-out"; const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, "rgba(0,0,0,1)"); g.addColorStop(0.35, "rgba(0,0,0,0.85)"); g.addColorStop(1, "rgba(0,0,0,0)");
  c.globalAlpha = 1; c.fillStyle = g; c.fillRect(Math.min(x0, x1) - 2000, Math.min(y0, y1) - 2000, 6000, 6000); c.restore();
};
/** a cast shadow on the ground: the foot line [xa..xb] at y thrown right by `len`, ramped to nothing */
export const longShadow = (c: Ctx, xa: number, xb: number, y: number, len: number, depth: number, a = 0.28) => {
  poly(c, [[xa, y], [xb, y], [xb + len, y + depth], [xa + len * 0.6, y + depth]]);
  const g = c.createLinearGradient(xa, y, xb + len, y + depth); g.addColorStop(0, `rgba(7,65,42,${a})`); g.addColorStop(1, "rgba(7,65,42,0)"); fill(c, g);
};
export const groundShadow = (c: Ctx, x: number, y: number, rx: number, ry: number, a = 0.22) => { ell(c, x + rx * 0.12, y, rx, ry); fill(c, `rgba(7,65,42,${a})`); };

// ---------------------------------------------------------------- sky, sun, clouds, hills
export type Mood = { sky: string; skyL: string; sun: string; glow: string; far: string; mid: string; tint: number };
export const MOOD = {
  day: { sky: K.sky, skyL: K.skyL, sun: K.harvest, glow: "#F4DDA0", far: "#A9CDB2", mid: "#7DB57E", tint: 0 },
  dusk: { sky: "#F3C99A", skyL: "#F8E3C4", sun: "#F29B4B", glow: "#F7C887", far: "#C7A98F", mid: "#9C9670", tint: 0 },
  smog: { sky: "#BEBBB0", skyL: "#CFCCC2", sun: "#D9C9A3", glow: "#CFC4AA", far: "#A9A79B", mid: "#959585", tint: 0.55 },
  eve: { sky: "#E9B98F", skyL: "#F4D9B7", sun: "#E98A43", glow: "#F2BF86", far: "#B79C86", mid: "#8E8E6A", tint: 0 },
} satisfies Record<string, Mood>;
export const blendMood = (a: Mood, b: Mood, t: number): Mood => ({ sky: mix(a.sky, b.sky, t), skyL: mix(a.skyL, b.skyL, t), sun: mix(a.sun, b.sun, t), glow: mix(a.glow, b.glow, t), far: mix(a.far, b.far, t), mid: mix(a.mid, b.mid, t), tint: lerp(a.tint, b.tint, t) });

export const sky = (c: Ctx, m: Mood, horizon: number) => {
  c.fillStyle = m.sky; c.fillRect(-50, -50, 1180, horizon + 60);
  // flat bands toward the horizon (vector apps do bands, not gradients)
  [[0.62, 0.35], [0.78, 0.7]].forEach(([at, t]) => { c.fillStyle = mix(m.sky, m.skyL, t); c.fillRect(-50, horizon * at, 1180, horizon * (1 - at) + 10); });
};
export const sun = (c: Ctx, m: Mood, x: number, y: number, r: number, f: number) => {
  circ(c, x, y, r * 1.9 + Math.sin(f * 0.05) * 4); fill(c, m.glow + "55"); circ(c, x, y, r * 1.45); fill(c, m.glow + "99"); circ(c, x, y, r); fill(c, m.sun);
};
export const cloud = (c: Ctx, x: number, y: number, s: number, col: string) => {
  const a: P[] = [[x - 110 * s, y], [x - 92 * s, y - 28 * s], [x - 52 * s, y - 40 * s], [x - 26 * s, y - 72 * s], [x + 22 * s, y - 78 * s], [x + 52 * s, y - 46 * s], [x + 90 * s, y - 40 * s], [x + 112 * s, y]];
  poly(c, smooth(a, false, 10)); fill(c, col);
};
export const clouds = (c: Ctx, f: number, col: string, set: [number, number, number][]) => set.forEach(([x, y, s], i) => cloud(c, ((x + f * (0.35 + i * 0.12) + 260) % 1600) - 260, y, s, col));
/** a smooth ridge closed down to `base` */
export const ridge = (c: Ctx, top: P[], base: number, col: string) => { const t = smooth(top, false, 10); poly(c, [...t, [t[t.length - 1][0], base], [t[0][0], base]]); fill(c, col); };

// ---------------------------------------------------------------- field rows
/** perspective field: horizontal rows from horizon `y0` down to `y1`, alternating fills */
export const fieldRows = (c: Ctx, y0: number, y1: number, a: string, b: string, n = 9) => {
  c.fillStyle = a; c.fillRect(-50, y0, 1180, y1 - y0);
  for (let i = 0; i < n; i++) { const t0 = Math.pow(i / n, 1.7), t1 = Math.pow((i + 0.45) / n, 1.7); c.fillStyle = b; c.fillRect(-50, lerp(y0, y1, t0), 1180, (y1 - y0) * (t1 - t0)); }
};
/** stubble: short upright straw slivers in rows */
export const stubble = (c: Ctx, y0: number, y1: number, col: string, seed: number, sway = 0) => {
  const r = rng(seed); c.fillStyle = col;
  for (let row = 0; row < 14; row++) {
    const t = Math.pow(row / 13, 1.6), y = lerp(y0, y1, t), sc = lerp(0.35, 1.4, t), gap = 34 * sc;
    for (let x = -20 + (row % 2) * gap * 0.5; x < 1100; x += gap) { const h = (14 + r() * 10) * sc, w = 4 * sc, lean = (r() - 0.5) * 6 * sc + sway * sc; poly(c, [[x - w, y], [x + w, y], [x + lean + w * 0.3, y - h], [x + lean - w * 0.3, y - h]]); c.fill(); }
  }
};
/** paddy plants: tufts of blades that sway */
export const paddyTuft = (c: Ctx, x: number, y: number, s: number, f: number, col: string, colD: string, ph: number) => {
  const sw = Math.sin(f * 0.06 + ph) * 6 * s;
  [[-1, colD], [0, col], [1, colD], [0.5, col], [-0.5, col]].forEach(([d, cl]) => { const dx = (d as number) * 16 * s; poly(c, smooth([[x + dx * 0.3 - 4 * s, y], [x + dx + sw * 0.6, y - 40 * s], [x + dx * 1.6 + sw, y - 78 * s], [x + dx + sw * 0.6 + 3 * s, y - 40 * s], [x + dx * 0.3 + 4 * s, y]], false, 6)); fill(c, cl as string); });
};

// ---------------------------------------------------------------- fire and smoke
/** a flat flame: three nested teardrops that flicker */
export const flame = (c: Ctx, x: number, y: number, h: number, f: number, ph: number) => {
  if (h <= 1) return;
  const layer = (k: number, col: string, d: number) => {
    const hh = h * k * (1 + 0.12 * Math.sin(f * 0.55 + ph + d)), w = hh * 0.42, lean = Math.sin(f * 0.31 + ph * 2 + d) * w * 0.35;
    poly(c, smooth([[x - w, y], [x - w * 0.8, y - hh * 0.35], [x - w * 0.25 + lean * 0.5, y - hh * 0.7], [x + lean, y - hh], [x + w * 0.35 + lean * 0.4, y - hh * 0.62], [x + w * 0.85, y - hh * 0.3], [x + w, y]], false, 8)); fill(c, col);
  };
  layer(1, K.fireR, 0); layer(0.72, K.fireO, 1.3); layer(0.42, K.fireY, 2.1);
};
/** a column of smoke puffs rising from (x,y); `amt` 0..1 grows it */
export const smokeColumn = (c: Ctx, x: number, y: number, f: number, amt: number, col: string, seed: number, scale = 1, drift = 0.8) => {
  if (amt <= 0) return; const r = rng(seed);
  for (let i = 0; i < 9; i++) {
    const per = 70 + r() * 30, t = ((f + r() * per) % per) / per, life = t * amt;
    const px = x + t * 120 * drift * scale + Math.sin(f * 0.03 + i) * 10 * scale, py = y - t * 420 * scale * amt, rad = (24 + t * 70) * scale * (0.6 + 0.4 * amt);
    c.globalAlpha = (1 - t) * 0.85 * clamp(amt * 2); circ(c, px, py, rad); fill(c, col); void life;
  }
  c.globalAlpha = 1;
};

// ---------------------------------------------------------------- props
/** rectangular straw bale, origin bottom centre */
export const bale = (c: Ctx, env: Env, x: number, y: number, s = 1, rot = 0, seed = 1) => {
  c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s);
  const w = 150, h = 92; rr(c, -w / 2, -h, w, h, 12); fill(c, K.straw);
  rr(c, -w / 2, -h, w, h, 12); grain(c, env, 0.5, -w / 2, -h, w / 2, 0);
  rr(c, -w / 2, -h * 0.28, w, h * 0.28, [0, 0, 12, 12]); fill(c, K.strawD);
  rr(c, -w / 2 + 8, -h + 6, w - 16, 12, 6); fill(c, K.strawL);
  const r = rng(seed); c.fillStyle = K.strawD;
  for (let i = 0; i < 14; i++) { const px = -w / 2 + 12 + r() * (w - 24), py = -h + 22 + r() * (h * 0.5); capsule(c, [px, py], [px + 10 + r() * 12, py + (r() - 0.5) * 4], 1.6); c.fill(); }
  [-36, 36].forEach((tx) => { c.fillStyle = K.forest2; c.fillRect(tx - 3.5, -h, 7, h); });
  c.restore();
};
/** a wheel: tyre with lugs, rim, hub; `ang` = rotation */
export const wheel = (c: Ctx, x: number, y: number, r: number, ang: number, rim = K.harvest) => {
  circ(c, x, y, r); fill(c, K.charcoal);
  c.fillStyle = K.charcoalL; for (let i = 0; i < 12; i++) { const a = ang + (i / 12) * Math.PI * 2; c.save(); c.translate(x + Math.cos(a) * r * 0.93, y + Math.sin(a) * r * 0.93); c.rotate(a); c.fillRect(-r * 0.07, -r * 0.09, r * 0.14, r * 0.18); c.restore(); }
  circ(c, x, y, r * 0.58); fill(c, rim); circ(c, x, y, r * 0.58); c.save(); c.clip(); c.fillStyle = K.harvestD; c.fillRect(x, y - r, r, r * 2); c.restore();
  c.fillStyle = K.charcoal; for (let i = 0; i < 5; i++) { const a = ang + (i / 5) * Math.PI * 2; circ(c, x + Math.cos(a) * r * 0.38, y + Math.sin(a) * r * 0.38, r * 0.06); c.fill(); }
  circ(c, x, y, r * 0.2); fill(c, K.forest);
};
/** tractor facing right, origin = ground between the wheels. `dist` = distance travelled (wheel spin). */
export const tractor = (c: Ctx, env: Env, x: number, y: number, s: number, dist: number, f: number, driver?: (c: Ctx) => void, puff = 0.6) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  const bob = Math.sin(f * 0.9) * 1.5 * Math.min(1, Math.abs(puff));
  longShadow(c, -260, 270, 0, 160, 26, 0.24);
  // exhaust smoke behind the pipe
  smokeColumn(c, 150, -350, f, puff, "#D9D6CC", 77, 0.35, -0.6);
  c.translate(0, bob);
  // canopy posts and roof
  c.fillStyle = K.charcoal; c.fillRect(-218, -470, 9, 330); c.fillRect(-36, -470, 9, 230);
  rr(c, -236, -486, 228, 22, 8); fill(c, K.harvest); rr(c, -236, -474, 228, 10, [0, 0, 8, 8]); fill(c, K.harvestD);
  // driver sits in the cab
  if (driver) { c.save(); c.translate(-128, -235); driver(c); c.restore(); }
  // seat
  rr(c, -175, -262, 80, 26, 8); fill(c, K.charcoal); rr(c, -184, -330, 22, 90, 8); fill(c, K.charcoal);
  // steering
  c.fillStyle = K.charcoal; c.save(); c.translate(-40, -300); c.rotate(-0.5); c.fillRect(-4, 0, 8, 70); ell(c, 0, 0, 30, 9); c.fill(); c.restore();
  // hood and chassis
  rr(c, -70, -150, 300, 38, 10); fill(c, K.charcoal);
  rr(c, -50, -256, 300, 118, [36, 30, 12, 12]); fill(c, K.leaf);
  rr(c, -50, -256, 300, 118, [36, 30, 12, 12]); grain(c, env, 0.45, -50, -256, 250, -138);
  rr(c, -50, -170, 300, 32, [0, 0, 12, 12]); fill(c, K.forest2);
  rr(c, -36, -246, 250, 14, 7); fill(c, K.leafL);
  rr(c, 226, -246, 34, 108, [10, 16, 10, 10]); fill(c, K.forest);
  c.fillStyle = K.forest2; for (let i = 0; i < 4; i++) c.fillRect(232, -232 + i * 22, 22, 8);
  circ(c, 246, -214, 14); fill(c, K.paper);
  // exhaust pipe
  rr(c, 143, -350, 14, 100, 6); fill(c, K.charcoal); rr(c, 139, -356, 22, 14, 5); fill(c, K.charcoalL);
  // rear fender
  c.beginPath(); c.arc(-130, -125, 150, Math.PI, Math.PI * 2); c.arc(-130, -125, 128, Math.PI * 2, Math.PI, true); c.closePath(); fill(c, K.leaf);
  c.beginPath(); c.arc(-130, -125, 150, Math.PI * 1.5, Math.PI * 2); c.arc(-130, -125, 128, Math.PI * 2, Math.PI * 1.5, true); c.closePath(); fill(c, K.forest2);
  // wheels
  wheel(c, -130, -125, 125, dist / 125); wheel(c, 190, -68, 68, dist / 68);
  c.restore();
};
/** a baler behind the tractor (to the LEFT of the tractor origin) */
export const baler = (c: Ctx, env: Env, x: number, y: number, s: number, dist: number, f: number, chew: number) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  longShadow(c, -160, 120, 0, 90, 20, 0.2);
  rr(c, 100, -120, 140, 14, 6); fill(c, K.charcoal); // drawbar
  const j = Math.sin(f * 1.3) * 2 * chew;
  rr(c, -160, -250 + j, 260, 150, 14); fill(c, K.harvest);
  rr(c, -160, -250 + j, 260, 150, 14); grain(c, env, 0.4, -160, -250, 100, -100);
  rr(c, -160, -150 + j, 260, 50, [0, 0, 14, 14]); fill(c, K.harvestD);
  c.fillStyle = K.forest; c.fillRect(-150, -232 + j, 240, 14); c.fillRect(-150, -205 + j, 240, 6);
  // pickup teeth at the front, spinning
  rr(c, 60, -108, 80, 46, 18); fill(c, K.charcoal);
  c.fillStyle = K.charcoalL; for (let i = 0; i < 5; i++) { const a = f * 0.4 + i * 1.25; c.fillRect(70 + i * 14, -86 + Math.sin(a) * 14, 5, 22); }
  // chute at the back
  poly(c, [[-160, -150 + j], [-210, -120], [-210, -100], [-160, -110 + j]]); fill(c, K.forest2);
  wheel(c, -30, -58, 58, dist / 58, K.metal);
  c.restore();
};
/** pellet plant: a building with hopper, chimney and a chute; origin bottom-left; `work` 0..1 */
export const plant = (c: Ctx, env: Env, x: number, y: number, s: number, f: number, work: number, steam = 0.7) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  const sh = work > 0 ? Math.sin(f * 1.7) * 2 * work : 0;
  longShadow(c, 0, 460, 0, 220, 34, 0.26);
  smokeColumn(c, 400, -650, f, steam, K.paper, 91, 0.75, 0.6);
  c.translate(sh, 0);
  // chimney
  rr(c, 372, -650, 56, 300, [8, 8, 0, 0]); fill(c, K.forest); c.fillStyle = K.harvest; c.fillRect(372, -610, 56, 18);
  // hopper
  poly(c, [[30, -560], [190, -560], [140, -440], [80, -440]]); fill(c, K.metal); poly(c, [[110, -560], [190, -560], [140, -440], [110, -440]]); fill(c, K.metalD);
  // building
  rr(c, 0, -440, 460, 440, [10, 10, 0, 0]); fill(c, K.paper);
  rr(c, 300, -440, 160, 440, [0, 10, 0, 0]); fill(c, "#E3DDCC");
  rr(c, 0, -440, 460, 440, [10, 10, 0, 0]); grain(c, env, 0.35, 0, -440, 460, 0);
  rr(c, -16, -466, 492, 40, 8); fill(c, K.forest);
  // gear
  const ga = f * 0.08 * (0.3 + work * 2.5); c.save(); c.translate(140, -270); c.rotate(ga); c.fillStyle = K.harvest;
  for (let i = 0; i < 10; i++) { c.save(); c.rotate((i / 10) * Math.PI * 2); c.fillRect(-11, -78, 22, 24); c.restore(); }
  circ(c, 0, 0, 62); fill(c, K.harvest); circ(c, 0, 0, 40); fill(c, K.harvestD); circ(c, 0, 0, 16); fill(c, K.forest); c.restore();
  c.save(); c.translate(240, -320); c.rotate(-ga * 1.6); c.fillStyle = K.forest2; for (let i = 0; i < 8; i++) { c.save(); c.rotate((i / 8) * Math.PI * 2); c.fillRect(-8, -48, 16, 16); c.restore(); } circ(c, 0, 0, 38); fill(c, K.forest2); circ(c, 0, 0, 14); fill(c, K.paper); c.restore();
  // door and window
  rr(c, 40, -150, 90, 150, [10, 10, 0, 0]); fill(c, K.forest);
  rr(c, 330, -360, 90, 70, 8); fill(c, "#BFE0E8"); c.fillStyle = "#DDF0F4"; c.fillRect(342, -350, 26, 50);
  // chute
  poly(c, [[300, -150], [330, -150], [420, -60], [390, -48]]); fill(c, K.metalD);
  c.restore();
};
/** a pellet (cylinder seen on its side) */
export const pellet = (c: Ctx, x: number, y: number, a: number, s: number, col: string) => { c.save(); c.translate(x, y); c.rotate(a); rr(c, -9 * s, -4.5 * s, 18 * s, 9 * s, 4.5 * s); fill(c, col); c.fillStyle = "rgba(255,240,200,0.35)"; c.fillRect(-7 * s, -3.5 * s, 14 * s, 2.5 * s); c.restore(); };
export const PELLET = ["#B9852F", "#A8742A", "#C99640"];
/** a growing heap of pellets, origin bottom centre, `amt` 0..1 */
export const pelletHeap = (c: Ctx, x: number, y: number, s: number, amt: number, seed: number) => {
  if (amt <= 0) return; const w = 150 * s * (0.4 + 0.6 * amt), h = 90 * s * amt;
  poly(c, smooth([[x - w, y], [x - w * 0.6, y - h * 0.55], [x - w * 0.2, y - h * 0.95], [x + w * 0.15, y - h], [x + w * 0.6, y - h * 0.6], [x + w, y]], false, 8)); fill(c, "#A8742A");
  const r = rng(seed); for (let i = 0; i < 90 * amt; i++) { const u = (r() - 0.5) * 2, v = r(), px = x + u * w * 0.9, top = h * (1 - Math.abs(u)) ** 0.8; if (top < 4) continue; pellet(c, px, y - v * top, r() * 3, s, PELLET[i % 3]); }
};
/** village house, origin bottom-left */
export const house = (c: Ctx, env: Env, x: number, y: number, w: number, h: number, lit = 0, f = 0) => {
  longShadow(c, x, x + w, y, w * 0.5, 16, 0.22);
  rr(c, x, y - h, w, h, 4); fill(c, K.wall); rr(c, x + w * 0.68, y - h, w * 0.32, h, [0, 4, 0, 0]); fill(c, K.wallD);
  rr(c, x, y - h, w, h, 4); grain(c, env, 0.35, x, y - h, x + w, y);
  rr(c, x - 10, y - h - 18, w + 20, 22, 5); fill(c, K.roof);
  rr(c, x + w * 0.38, y - h * 0.62, w * 0.24, h * 0.62, [w * 0.12, w * 0.12, 0, 0]); fill(c, lit ? mix(K.charcoal, "#F5B860", lit * 0.8) : K.charcoal);
  rr(c, x + w * 0.1, y - h * 0.72, w * 0.18, w * 0.18, 4); fill(c, lit ? mix("#5E6E68", "#FFD27A", lit) : "#5E6E68");
  if (lit > 0) { [0.2, 0.5, 0.8].forEach((u, i) => diya(c, x + w * u, y - 4, 1, f, lit, i)); }
};
export const diya = (c: Ctx, x: number, y: number, s: number, f: number, on: number, ph: number) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  circ(c, 0, -22, 26 * on); fill(c, `rgba(255,200,90,${0.25 * on})`);
  poly(c, smooth([[-16, -10], [-10, 0], [10, 0], [16, -10]], false, 6)); fill(c, K.diya);
  if (on > 0) flame(c, 0, -10, 20 * on, f, ph * 2.1);
  c.restore();
};
/** India-style goods truck seen from behind, loaded with bales; origin bottom centre */
export const truckRear = (c: Ctx, env: Env, x: number, y: number, s: number, f: number) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  ell(c, 0, 4, 190, 22); fill(c, "rgba(7,65,42,0.25)");
  [-120, 120].forEach((wx) => { rr(c, wx - 34, -78, 68, 78, 14); fill(c, K.charcoal); });
  rr(c, -170, -120, 340, 46, 6); fill(c, K.charcoal);
  rr(c, -175, -300, 350, 190, 10); fill(c, K.harvest);
  rr(c, -175, -300, 350, 190, 10); grain(c, env, 0.4, -175, -300, 175, -110);
  c.fillStyle = K.forest; c.fillRect(-175, -170, 350, 26); c.fillStyle = K.paper; c.font = "800 22px Archivo"; c.textAlign = "center"; c.fillText("HORN OK PLEASE", 0, -150);
  c.fillStyle = K.harvestD; c.fillRect(-60, -300, 6, 130); c.fillRect(54, -300, 6, 130);
  [-150, 150].forEach((lx) => { rr(c, lx - 14, -112, 28, 18, 4); fill(c, K.red); });
  // bales stacked on top
  const rows: [number, number][] = [[-110, -300], [0, -300], [110, -300], [-55, -392], [55, -392]];
  rows.forEach(([bx, by], i) => bale(c, env, bx, by, 0.72, 0, 40 + i));
  c.restore();
};
/** truck side view facing right, loaded with bales; origin ground centre */
export const truckSide = (c: Ctx, env: Env, x: number, y: number, s: number, dist: number, f: number, load = 1) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  longShadow(c, -260, 280, 0, 150, 24, 0.24);
  const bob = Math.sin(f * 0.8) * 1.5; c.translate(0, bob);
  rr(c, -260, -150, 500, 40, 6); fill(c, K.charcoal);
  // cargo box
  rr(c, -260, -330, 330, 190, 10); fill(c, K.harvest); rr(c, -260, -330, 330, 190, 10); grain(c, env, 0.4, -260, -330, 70, -140);
  c.fillStyle = K.forest; c.fillRect(-260, -200, 330, 22); c.fillStyle = K.harvestD; for (let i = 1; i < 4; i++) c.fillRect(-260 + i * 82, -330, 6, 130);
  for (let i = 0; i < Math.round(load * 5); i++) bale(c, env, -200 + (i % 3) * 110 + (i > 2 ? 55 : 0), i > 2 ? -422 : -330, 0.7, 0, 60 + i);
  // cab
  rr(c, 90, -350, 150, 210, [30, 50, 8, 8]); fill(c, K.leaf); rr(c, 90, -350, 150, 210, [30, 50, 8, 8]); grain(c, env, 0.4, 90, -350, 240, -140);
  rr(c, 150, -330, 74, 80, [10, 30, 6, 6]); fill(c, "#BFE0E8"); c.fillStyle = "#DDF0F4"; c.fillRect(160, -320, 18, 60);
  rr(c, 228, -190, 18, 30, 4); fill(c, K.harvest);
  wheel(c, -170, -62, 62, dist / 62, K.metal); wheel(c, -40, -62, 62, dist / 62, K.metal); wheel(c, 170, -62, 62, dist / 62, K.metal);
  c.restore();
};
export const tree = (c: Ctx, env: Env, x: number, y: number, s: number, f: number, col = K.leaf, colD = K.forest2) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  longShadow(c, -30, 30, 0, 200, 30, 0.22);
  poly(c, [[-22, 0], [22, 0], [14, -220], [-14, -220]]); fill(c, "#7A5A3C"); poly(c, [[2, 0], [22, 0], [14, -220], [4, -220]]); fill(c, "#654A31");
  const sw = Math.sin(f * 0.04) * 4;
  spoly(c, [[-170 + sw, -230], [-150 + sw, -330], [-80 + sw, -400], [10 + sw, -420], [110 + sw, -380], [170 + sw, -300], [160 + sw, -220], [60, -190], [-60, -190]]); fill(c, col);
  spoly(c, [[-170 + sw, -230], [-150 + sw, -330], [-80 + sw, -400], [10 + sw, -420], [110 + sw, -380], [170 + sw, -300], [160 + sw, -220], [60, -190], [-60, -190]]); grain(c, env, 0.5, -170, -420, 170, -190);
  spoly(c, [[40 + sw, -400], [120 + sw, -370], [170 + sw, -300], [160 + sw, -222], [70, -194], [110, -280]]); fill(c, colD);
  c.restore();
};

// ---------------------------------------------------------------- people
export type Pose = { armL?: number; armR?: number; tilt?: number; back?: boolean; blink?: boolean; mouth?: number; torch?: number; f?: number; sit?: boolean; lean?: number };
const arm = (c: Ctx, sx: number, sy: number, ang: number, len: number, w: number, sleeve: string, hand: string, fore = 0.62) => {
  const ex = sx + Math.sin(ang) * len, ey = sy + Math.cos(ang) * len, mx = sx + Math.sin(ang) * len * fore, my = sy + Math.cos(ang) * len * fore;
  capsule(c, [sx, sy], [ex, ey], w); fill(c, hand); capsule(c, [sx, sy], [mx, my], w + 2); fill(c, sleeve); circ(c, ex, ey, w * 0.95); fill(c, hand);
  return [ex, ey] as P;
};
/** Dadaji: a Punjabi grandfather, white turban, white beard, blue kurta and white pyjama. Origin at the feet, ~520 tall. */
export const dadaji = (c: Ctx, env: Env, x: number, y: number, s: number, p: Pose = {}) => {
  const f = p.f ?? 0; c.save(); c.translate(x, y); c.scale(s, s); c.rotate(p.lean ?? 0);
  if (!p.sit) { groundShadow(c, 10, 0, 110, 16); }
  // legs
  if (p.sit) {
    rr(c, -58, -128, 46, 124, 18); fill(c, K.pyjama); rr(c, 12, -128, 46, 124, 18); fill(c, K.pyjamaD);
    rr(c, -72, -162, 144, 56, 26); fill(c, K.pyjama); rr(c, 4, -162, 68, 56, [0, 26, 26, 0]); fill(c, K.pyjamaD);
    rr(c, -62, -14, 56, 18, 9); fill(c, "#6B4A2E"); rr(c, 8, -14, 56, 18, 9); fill(c, "#6B4A2E");
  } else {
    rr(c, -58, -175, 50, 168, 20); fill(c, K.pyjama); rr(c, 8, -175, 50, 168, 20); fill(c, K.pyjamaD);
    rr(c, -66, -14, 62, 18, 9); fill(c, "#6B4A2E"); rr(c, 4, -14, 62, 18, 9); fill(c, "#6B4A2E");
  }
  const top = p.sit ? 12 : 0; c.translate(0, top);
  // arms behind for the back view are drawn after; front view arms after kurta
  const kurta: P[] = [[-80, -378], [80, -378], [96, -170], [92, -140], [-92, -140], [-96, -170]];
  if (p.back) {
    rr(c, -82, -390, 164, 250, [40, 40, 14, 14]); fill(c, K.kurta);
    rr(c, 10, -390, 72, 250, [0, 40, 14, 0]); fill(c, K.kurtaD);
    rr(c, -82, -390, 164, 250, [40, 40, 14, 14]); grain(c, env, 0.4, -82, -390, 82, -140);
  } else {
    spoly(c, kurta, 4); fill(c, K.kurta); poly(c, [[20, -378], [80, -378], [96, -170], [92, -140], [30, -140]]); fill(c, K.kurtaD);
    spoly(c, kurta, 4); grain(c, env, 0.4, -96, -378, 96, -140);
    poly(c, [[-10, -378], [10, -378], [6, -300], [-6, -300]]); fill(c, K.kurtaD);
  }
  // arms
  const ws = 22, len = 200;
  const handL = arm(c, -74, -362, -(p.armL ?? 0.12), len, ws, K.kurta, K.skin), handR = arm(c, 74, -362, p.armR ?? 0.12, len, ws, K.kurtaD, K.skinD);
  if (p.torch && p.torch > 0) { // a burning bundle of straw in the right hand
    c.save(); c.translate(handR[0], handR[1]); c.rotate(-0.5); rr(c, -6, -10, 12, 70, 4); fill(c, "#7A5A3C"); poly(c, [[-14, -10], [14, -10], [10, -40], [-10, -40]]); fill(c, K.strawD); flame(c, 0, -34, 80 * p.torch, f, 1.7); c.restore();
  }
  void handL;
  // head
  c.save(); c.translate(0, -430); c.rotate(p.tilt ?? 0);
  rr(c, -16, 20, 32, 40, 8); fill(c, K.skinD); // neck
  if (p.back) {
    ell(c, 0, -10, 48, 56); fill(c, K.skinD);
    rr(c, -26, 8, 52, 46, 14); fill(c, K.skinD);
    spoly(c, [[-56, -2], [-62, -48], [-38, -92], [0, -104], [38, -92], [62, -48], [56, -2], [0, 10]], 8); fill(c, K.turban);
    spoly(c, [[-56, -12], [-40, -60], [0, -78], [40, -60], [56, -12], [0, -36]], 8); fill(c, K.turbanD);
  } else {
    ell(c, -46, -6, 10, 16); fill(c, K.skinD); ell(c, 46, -6, 10, 16); fill(c, K.skinD);
    ell(c, 0, -6, 46, 54); fill(c, K.skin);
    poly(c, [[14, -60], [46, -30], [46, 20], [14, 40]]); c.save(); c.clip(); ell(c, 0, -6, 46, 54); fill(c, K.skinL + "00"); c.restore();
    // beard and moustache
    spoly(c, [[-46, -4], [-40, 40], [-22, 76], [0, 92], [22, 76], [40, 40], [46, -4], [30, 14], [0, 22], [-30, 14]], 8); fill(c, K.beard);
    spoly(c, [[8, 22], [30, 14], [46, -4], [40, 40], [22, 76], [0, 92]], 8); fill(c, K.beardD);
    spoly(c, [[-30, 12], [-12, 2], [0, 6], [12, 2], [30, 12], [12, 16], [0, 12], [-12, 16]], 6); fill(c, K.beard);
    if (p.mouth && p.mouth > 0) { ell(c, 0, 24, 10, 6 * p.mouth); fill(c, "#5A2E22"); }
    // nose, eyes, brows
    poly(c, smooth([[-4, -20], [6, -2], [-2, 4], [-8, 0]], true, 4)); fill(c, K.skinD);
    if (p.blink) { c.fillStyle = K.charcoal; c.fillRect(-26, -22, 14, 3); c.fillRect(12, -22, 14, 3); } else { ell(c, -19, -20, 5, 6.5); fill(c, K.charcoal); ell(c, 19, -20, 5, 6.5); fill(c, K.charcoal); }
    rr(c, -30, -38, 20, 6, 3); fill(c, K.beard); rr(c, 10, -38, 20, 6, 3); fill(c, K.beard);
    // turban: wound layers crossing to a peak at the front
    spoly(c, [[-52, -26], [-58, -64], [-36, -100], [0, -112], [36, -100], [58, -64], [52, -26], [26, -42], [0, -50], [-26, -42]], 8); fill(c, K.turban);
    spoly(c, [[-52, -30], [-46, -60], [0, -46], [40, -84], [58, -64], [52, -26], [26, -42], [0, -50], [-26, -42]], 8); fill(c, K.turbanD);
    spoly(c, [[-40, -88], [0, -70], [40, -96], [36, -100], [0, -112], [-36, -100]], 8); fill(c, K.turban);
  }
  c.restore();
  c.restore();
};
/** the grandson as a boy (~300 tall), origin at the feet */
export const kid = (c: Ctx, env: Env, x: number, y: number, s: number, p: Pose = {}) => {
  c.save(); c.translate(x, y); c.scale(s, s); c.rotate(p.lean ?? 0);
  if (!p.sit) groundShadow(c, 6, 0, 66, 10);
  if (p.sit) { rr(c, -28, -100, 24, 92, 10); fill(c, K.skin); rr(c, 4, -100, 24, 92, 10); fill(c, K.skinD); rr(c, -40, -132, 80, 40, 14); fill(c, K.kidShort); }
  else { rr(c, -30, -104, 28, 96, 11); fill(c, K.skin); rr(c, 2, -104, 28, 96, 11); fill(c, K.skinD); rr(c, -34, -130, 68, 46, 10); fill(c, K.kidShort); }
  rr(c, -36, -12, 34, 12, 6); fill(c, K.charcoal); rr(c, 2, -12, 34, 12, 6); fill(c, K.charcoal);
  c.translate(0, p.sit ? 6 : 0);
  rr(c, -44, -222, 88, 104, [26, 26, 10, 10]); fill(c, K.kidTee); rr(c, 8, -222, 36, 104, [0, 26, 10, 0]); fill(c, K.kidTeeD);
  arm(c, -40, -210, -(p.armL ?? 0.15), 108, 12, K.kidTee, K.skin, 0.35); arm(c, 40, -210, p.armR ?? 0.15, 108, 12, K.kidTeeD, K.skinD, 0.35);
  c.save(); c.translate(0, -262); c.rotate(p.tilt ?? 0);
  rr(c, -10, 14, 20, 22, 6); fill(c, K.skinD);
  ell(c, -36, 2, 8, 12); fill(c, K.skinD); ell(c, 36, 2, 8, 12); fill(c, K.skinD);
  ell(c, 0, 0, 36, 40); fill(c, K.skin);
  spoly(c, [[-38, -2], [-36, -30], [-14, -46], [14, -46], [36, -30], [38, -4], [24, -22], [-4, -26], [-26, -16]], 6); fill(c, K.hair);
  if (p.blink) { c.fillStyle = K.charcoal; c.fillRect(-20, -4, 11, 3); c.fillRect(9, -4, 11, 3); } else { ell(c, -14, -2, 4.5, 5.5); fill(c, K.charcoal); ell(c, 14, -2, 4.5, 5.5); fill(c, K.charcoal); }
  if (p.mouth && p.mouth > 0) { ell(c, 0, 20, 7, 6 * p.mouth); fill(c, "#5A2E22"); } else { rr(c, -7, 18, 14, 3, 2); fill(c, K.skinD); }
  c.restore();
  c.restore();
};
/** the grandson grown up (~480 tall), origin at the feet; `upper` draws only the torso and head (for the tractor seat) */
export const grandson = (c: Ctx, env: Env, x: number, y: number, s: number, p: Pose & { upper?: boolean } = {}) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  if (!p.upper) {
    groundShadow(c, 8, 0, 96, 14);
    rr(c, -50, -200, 46, 192, 18); fill(c, K.jeans); rr(c, 4, -200, 46, 192, 18); fill(c, K.jeansD);
    rr(c, -58, -16, 56, 18, 9); fill(c, K.paper); rr(c, 2, -16, 56, 18, 9); fill(c, K.paper);
  } else c.translate(0, 200);
  rr(c, -70, -370, 140, 190, [36, 36, 12, 12]); fill(c, K.tee); rr(c, 14, -370, 56, 190, [0, 36, 12, 0]); fill(c, K.teeD);
  rr(c, -70, -370, 140, 190, [36, 36, 12, 12]); grain(c, env, 0.35, -70, -370, 70, -180);
  arm(c, -64, -352, -(p.armL ?? 0.12), 180, 18, K.tee, K.skin, 0.32); arm(c, 64, -352, p.armR ?? 0.12, 180, 18, K.teeD, K.skinD, 0.32);
  c.save(); c.translate(0, -420); c.rotate(p.tilt ?? 0);
  rr(c, -15, 18, 30, 40, 8); fill(c, K.skinD);
  ell(c, -42, -2, 9, 14); fill(c, K.skinD); ell(c, 42, -2, 9, 14); fill(c, K.skinD);
  ell(c, 0, -4, 42, 50); fill(c, K.skin);
  spoly(c, [[-42, 6], [-34, 34], [-14, 48], [14, 48], [34, 34], [42, 6], [30, 22], [0, 30], [-30, 22]], 6); fill(c, "#3B2A22");
  spoly(c, [[-44, -6], [-44, -38], [-20, -60], [16, -62], [42, -42], [46, -8], [30, -34], [-6, -40], [-30, -26]], 6); fill(c, K.hair);
  if (p.blink) { c.fillStyle = K.charcoal; c.fillRect(-24, -12, 12, 3); c.fillRect(12, -12, 12, 3); } else { ell(c, -17, -10, 4.5, 6); fill(c, K.charcoal); ell(c, 17, -10, 4.5, 6); fill(c, K.charcoal); }
  rr(c, -26, -26, 16, 5, 2.5); fill(c, K.hair); rr(c, 10, -26, 16, 5, 2.5); fill(c, K.hair);
  rr(c, -10, 18, 20, 4, 2); fill(c, "#5A2E22");
  c.restore(); c.restore();
};
export const charpai = (c: Ctx, env: Env, x: number, y: number, w: number) => {
  longShadow(c, x, x + w, y, 140, 24, 0.24);
  [x + 10, x + w - 30].forEach((lx) => { rr(c, lx, y - 120, 20, 120, 6); fill(c, "#7A5A3C"); });
  rr(c, x, y - 138, w, 30, 8); fill(c, "#8C6A46");
  c.fillStyle = "#E7D7B4"; for (let i = 0; i < Math.floor(w / 22); i++) c.fillRect(x + 12 + i * 22, y - 134, 12, 22);
  rr(c, x, y - 112, w, 10, 4); fill(c, "#6E5236");
};

// ---------------------------------------------------------------- captions
export type Cue = { a: number; b: number; words: { t: string; s: number }[] };
export const caption = (c: Ctx, f: number, cues: Cue[], y = 1500) => {
  const cue = cues.find((q) => f >= q.a && f < q.b); if (!cue) return;
  const t = ease.out(ramp(f, cue.a, cue.a + 6)), out = ramp(f, cue.b - 4, cue.b);
  c.save(); c.font = "800 54px Archivo"; c.textBaseline = "middle";
  let sp = c.measureText(" ").width, ws = cue.words.map((w) => c.measureText(w.t).width), tot = ws.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
  if (tot > 880) { const k = 880 / tot; c.font = `800 ${Math.floor(54 * k)}px Archivo`; sp *= k; ws = ws.map((w) => w * k); tot = 880; }
  const pw = tot + 72, ph = 92, x0 = 540 - pw / 2;
  c.globalAlpha = (1 - out); c.translate(0, (1 - t) * 18);
  rr(c, x0, y - ph / 2, pw, ph, 46); fill(c, "rgba(247,246,242,0.94)");
  let x = 540 - tot / 2; cue.words.forEach((w, i) => { c.fillStyle = f >= w.s ? K.forest : "rgba(7,65,42,0.42)"; c.fillText(w.t, x, y + 3); x += ws[i] + sp; });
  c.restore();
};
