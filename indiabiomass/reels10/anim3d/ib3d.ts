// IndiaBiomass 3D kit: a stylized toy-diorama world. Shape language: soft, rounded, chunky; every
// prop is a few bevelled pieces the way a model maker would cut them; matte clay-like materials with a
// low wide sheen; one warm sun with soft shadows on the ground, a sky fill, fog for depth.
// Characters are toy figures designed as silhouettes (big head, tapered kurta, stubby limbs), posed
// from the frame by the shot; this file only builds.
import * as THREE from "three";
import { rand } from "./stage";

export const C3 = {
  forest: "#07412A", forest2: "#0E5A3A", leaf: "#2F8A52", leafL: "#58A866", paddy: "#5FB24E", paddyD: "#3F8F3C", gold: "#E2B44E", goldD: "#C08F2C",
  harvest: "#E8B04B", harvestD: "#C98F2E", straw: "#E9C97E", strawD: "#C9A256", stubble: "#D8B866", soil: "#9A6B45", soilD: "#7A5236",
  paper: "#F7F6F2", charcoal: "#2A2F2C", skin: "#B77548", skinD: "#99603A", turban: "#F6F2E8", beard: "#F2EFE8", kurta: "#7FA8C9", pyjama: "#EEE9DD",
  hair: "#1E1A18", tee: "#1E7A4A", jeans: "#3E5A7A", kidTee: "#F0B53F", kidShort: "#2F5E8C", wall: "#EED9B4", wallD: "#D9BF92", roof: "#B0583A",
  brick: "#C46B45", wood: "#8A6342", woodD: "#6C4C31", metal: "#AEB8B4", sole: "#6B4A2E", red: "#D64B3A",
};

// ---------------------------------------------------------------- caches
const G = new Map<string, THREE.BufferGeometry>(), M = new Map<string, THREE.Material>();
const gk = <T extends THREE.BufferGeometry>(k: string, mk: () => T): T => { if (!G.has(k)) G.set(k, mk()); return G.get(k) as T; };
/** matte clay: rough, a faint wide sheen */
export const mat = (color: string, o: { rough?: number; emissive?: string; ei?: number; flat?: boolean } = {}) => {
  const k = `${color}|${o.rough ?? 0.82}|${o.emissive ?? ""}|${o.ei ?? 0}|${o.flat ? 1 : 0}`;
  if (!M.has(k)) M.set(k, new THREE.MeshStandardMaterial({ color, roughness: o.rough ?? 0.82, metalness: 0, emissive: o.emissive ?? "#000000", emissiveIntensity: o.ei ?? 0, flatShading: !!o.flat }));
  return M.get(k) as THREE.MeshStandardMaterial;
};
export const glowMat = (color: string) => { const k = `glow|${color}`; if (!M.has(k)) M.set(k, new THREE.MeshBasicMaterial({ color, toneMapped: false })); return M.get(k) as THREE.MeshBasicMaterial; };

// ---------------------------------------------------------------- geometry
/** a rounded box: corner-rounded outline extruded with a soft bevel, so every edge catches light */
export const rboxGeo = (w: number, h: number, d: number, r = 0.05) => gk(`rb${w}|${h}|${d}|${r}`, () => {
  r = Math.min(r, w / 2.2, h / 2.2, d / 2.2);
  const iw = w - 2 * r, ih = h - 2 * r, cr = Math.min(iw, ih) * 0.18, s = new THREE.Shape(), x = -iw / 2, y = -ih / 2;
  s.moveTo(x + cr, y); s.lineTo(x + iw - cr, y); s.quadraticCurveTo(x + iw, y, x + iw, y + cr); s.lineTo(x + iw, y + ih - cr); s.quadraticCurveTo(x + iw, y + ih, x + iw - cr, y + ih);
  s.lineTo(x + cr, y + ih); s.quadraticCurveTo(x, y + ih, x, y + ih - cr); s.lineTo(x, y + cr); s.quadraticCurveTo(x, y, x + cr, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(0.001, d - 2 * r), bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: 3, curveSegments: 4 });
  g.center(); g.computeVertexNormals(); return g;
});
export const sphGeo = (r: number, ws = 28, hs = 20) => gk(`sp${r}|${ws}`, () => new THREE.SphereGeometry(r, ws, hs));
export const capGeo = (r: number, len: number) => gk(`cap${r}|${len}`, () => new THREE.CapsuleGeometry(r, len, 6, 16));
export const cylGeo = (rt: number, rb: number, h: number, seg = 24) => gk(`cy${rt}|${rb}|${h}|${seg}`, () => new THREE.CylinderGeometry(rt, rb, h, seg));
export const mesh = (geo: THREE.BufferGeometry, m: THREE.Material, cast = true) => { const x = new THREE.Mesh(geo, m); x.castShadow = cast; x.receiveShadow = false; return x; };
const at = <T extends THREE.Object3D>(o: T, x: number, y: number, z: number): T => { o.position.set(x, y, z); return o; };

/** a deterministic straw texture (streaks along u) */
export const strawTex = (base: string, dark: string, seed = 5) => {
  const k = `tex|${base}|${dark}|${seed}`; if ((M.get(k) as unknown as THREE.Texture | undefined)) return M.get(k) as unknown as THREE.Texture;
  const n = 128, d = new Uint8Array(n * n * 4), a = new THREE.Color(base), b = new THREE.Color(dark), r = rand(seed);
  for (let i = 0; i < n * n; i++) { d[i * 4] = a.r * 255; d[i * 4 + 1] = a.g * 255; d[i * 4 + 2] = a.b * 255; d[i * 4 + 3] = 255; }
  for (let s = 0; s < 260; s++) { const y = Math.floor(r() * n), x0 = Math.floor(r() * n), L = 6 + Math.floor(r() * 26), k2 = 0.4 + r() * 0.6; for (let x = x0; x < x0 + L; x++) { const i = (y * n + (x % n)) * 4; d[i] = d[i] * (1 - k2) + b.r * 255 * k2; d[i + 1] = d[i + 1] * (1 - k2) + b.g * 255 * k2; d[i + 2] = d[i + 2] * (1 - k2) + b.b * 255 * k2; } }
  const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  M.set(k, t as unknown as THREE.Material); return t;
};
export const texMat = (tex: THREE.Texture, rough = 0.9) => { const k = `tm|${tex.uuid}`; if (!M.has(k)) M.set(k, new THREE.MeshStandardMaterial({ map: tex, roughness: rough })); return M.get(k) as THREE.MeshStandardMaterial; };

// ---------------------------------------------------------------- sky, light, ground
/** a gradient sky dome; colours set per frame with setSky */
export const skyDome = () => {
  const geo = new THREE.SphereGeometry(400, 32, 16), cols = new Float32Array(geo.attributes.position.count * 3);
  geo.setAttribute("color", new THREE.BufferAttribute(cols, 3));
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, toneMapped: false, depthWrite: false }));
  m.renderOrder = -10; return m;
};
const _a = new THREE.Color(), _b = new THREE.Color(), _c = new THREE.Color();
export const setSky = (dome: THREE.Mesh, top: string, horizon: string) => {
  const pos = dome.geometry.attributes.position, col = dome.geometry.attributes.color as THREE.BufferAttribute; _a.set(top); _b.set(horizon);
  for (let i = 0; i < pos.count; i++) { const y = pos.getY(i) / 400, t = Math.pow(Math.max(0, Math.min(1, y * 1.6)), 0.7); _c.copy(_b).lerp(_a, t); col.setXYZ(i, _c.r, _c.g, _c.b); }
  col.needsUpdate = true;
};
export type Lights = { sun: THREE.DirectionalLight; sky: THREE.HemisphereLight; fill: THREE.DirectionalLight; group: THREE.Group };
export const lights = (size = 12): Lights => {
  const group = new THREE.Group(), sun = new THREE.DirectionalLight("#fff0d8", 2.4), fill = new THREE.DirectionalLight("#cfe0ff", 0.5), sky = new THREE.HemisphereLight("#dff0ff", "#8a6a4a", 1.1);
  sun.position.set(-6, 10, 7); fill.position.set(6, 4, 6);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const cam = sun.shadow.camera as THREE.OrthographicCamera; cam.left = -size; cam.right = size; cam.top = size; cam.bottom = -size; cam.near = 0.5; cam.far = 60; cam.updateProjectionMatrix();
  const texel = (2 * size) / 2048; sun.shadow.bias = -0.0003; sun.shadow.normalBias = 1.5 * texel; sun.shadow.radius = 4;
  group.add(sun, sun.target, fill, sky); return { sun, sky, fill, group };
};
/** a round diorama tile: a top in `top`, a cut earth side, so wide shots read as a miniature */
export const tile = (r: number, top: string, depth = 0.6) => {
  const g = new THREE.Group();
  const side = new THREE.Mesh(cylGeo(r, r * 0.96, depth, 64), mat(C3.soil)); side.position.y = -depth / 2 - 0.01; side.receiveShadow = true; g.add(side);
  const lip = new THREE.Mesh(cylGeo(r * 0.995, r * 0.995, 0.06, 64), mat(C3.soilD)); lip.position.y = -depth * 0.55; g.add(lip);
  const t = new THREE.Mesh(new THREE.CircleGeometry(r, 64), mat(top, { rough: 0.95 })); t.rotation.x = -Math.PI / 2; t.receiveShadow = true; t.name = "top"; g.add(t);
  return g;
};
export const groundPlane = (size: number, color: string) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat(color, { rough: 0.96 })); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m; };
/** a soft low-poly hill for the distance */
export const hill = (r: number, h: number, color: string, seed: number) => {
  const g = new THREE.SphereGeometry(1, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), p = g.attributes.position, rr = rand(seed), ph = rr() * 6;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), k = 1 + 0.06 * Math.sin(Math.atan2(z, x) * 3 + ph); p.setXYZ(i, x * k, p.getY(i), z * k); }
  g.computeVertexNormals(); const m = new THREE.Mesh(g, mat(color, { rough: 0.97 })); m.scale.set(r, h, r * 0.7); m.receiveShadow = true; return m;
};
export const cloud = (seed: number, s = 1) => {
  const g = new THREE.Group(), r = rand(seed), m = mat("#FFFFFF", { rough: 1 });
  for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(sphGeo(1, 16, 12), m); const k = 0.6 + r() * 0.7; b.scale.set(k * 1.2, k, k); b.position.set((i - 2.5) * 0.9 + r() * 0.3, Math.sin(i / 5 * Math.PI) * 0.6, r() * 0.4); g.add(b); }
  const base = new THREE.Mesh(sphGeo(1, 16, 12), m); base.scale.set(3.4, 0.5, 1.1); g.add(base);
  g.scale.setScalar(s); return g;
};

// ---------------------------------------------------------------- crops, instanced
export type Crop = { mesh: THREE.InstancedMesh; spots: { x: number; z: number; s: number; ph: number }[] };
/** paddy: each tuft is a cone of blades; instanced */
export const paddyField = (count: number, place: (i: number) => { x: number; z: number; s: number } | null, seed: number): Crop => {
  const geo = gk("tuft", () => { const parts: THREE.BufferGeometry[] = []; for (let i = 0; i < 5; i++) { const c = new THREE.ConeGeometry(0.035, 0.55, 4, 1); c.translate(0, 0.275, 0); c.rotateZ((i - 2) * 0.22); c.rotateY(i * 1.3); parts.push(c); } return mergeGeos(parts); });
  const spots: Crop["spots"] = [], r = rand(seed);
  for (let i = 0; i < count; i++) { const p = place(i); if (p) spots.push({ ...p, ph: r() * 6.28 }); }
  const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: 0.85, flatShading: true }), spots.length); m.castShadow = true; m.receiveShadow = true;
  return { mesh: m, spots };
};
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _col = new THREE.Color();
export const poseCrop = (c: Crop, f: number, colA: string, colB: string, ripe: number, sway = 1) => {
  _a.set(colA); _b.set(colB);
  c.spots.forEach((s, i) => { _e.set(Math.sin(f * 0.07 + s.ph) * 0.08 * sway, s.ph, Math.cos(f * 0.05 + s.ph) * 0.06 * sway); _q.setFromEuler(_e); _p.set(s.x, 0, s.z); _s.setScalar(s.s); _m4.compose(_p, _q, _s); c.mesh.setMatrixAt(i, _m4); _col.copy(_a).lerp(_b, ripe).offsetHSL(0, 0, (Math.sin(s.ph * 3) * 0.04)); c.mesh.setColorAt(i, _col); });
  c.mesh.instanceMatrix.needsUpdate = true; if (c.mesh.instanceColor) c.mesh.instanceColor.needsUpdate = true;
};
/** stubble: short stalks left after harvest */
export const stubbleField = (count: number, place: (i: number) => { x: number; z: number } | null, seed: number, color = C3.goldD) => {
  const geo = gk("stalk", () => { const parts: THREE.BufferGeometry[] = []; for (let i = 0; i < 4; i++) { const c = new THREE.CylinderGeometry(0.012, 0.016, 0.16, 4); c.translate((i % 2) * 0.04 - 0.02, 0.08, (i > 1 ? 0.04 : -0.02)); c.rotateZ((i - 1.5) * 0.15); parts.push(c); } return mergeGeos(parts); });
  const r = rand(seed), pts: THREE.Matrix4[] = [];
  for (let i = 0; i < count; i++) { const p = place(i); if (!p) continue; _p.set(p.x, 0, p.z); _q.setFromEuler(_e.set(0, r() * 6.28, 0)); _s.setScalar(0.8 + r() * 0.5); pts.push(new THREE.Matrix4().compose(_p, _q, _s)); }
  const m = new THREE.InstancedMesh(geo, mat(color, { rough: 0.9 }), pts.length); pts.forEach((x, i) => m.setMatrixAt(i, x)); m.receiveShadow = true; return m;
};
/** merge simple non-indexed-compatible geometries (position + normal) */
export const mergeGeos = (parts: THREE.BufferGeometry[]) => {
  const list = parts.map((p) => (p.index ? p.toNonIndexed() : p)); let n = 0; list.forEach((p) => (n += p.attributes.position.count));
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3); let o = 0;
  list.forEach((p) => { p.computeVertexNormals(); pos.set(p.attributes.position.array as Float32Array, o * 3); nor.set(p.attributes.normal.array as Float32Array, o * 3); o += p.attributes.position.count; });
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.BufferAttribute(nor, 3)); return g;
};

// ---------------------------------------------------------------- fire and smoke
export type Fire = { group: THREE.Group; flames: THREE.Mesh[] };
export const fire = (n = 3, seed = 1): Fire => {
  const g = new THREE.Group(), r = rand(seed), flames: THREE.Mesh[] = [];
  const cone = gk("flame", () => new THREE.LatheGeometry([[0, 0], [0.1, 0.03], [0.16, 0.12], [0.15, 0.26], [0.1, 0.44], [0.045, 0.6], [0, 0.72]].map(([x, y]) => new THREE.Vector2(x, y)), 14));
  for (let i = 0; i < n; i++) { [["#E8562F", 1], ["#F5A623", 0.7], ["#FFE08A", 0.42]].forEach(([col, k], j) => { const m = new THREE.Mesh(cone, glowMat(col as string)); m.position.set((r() - 0.5) * 0.4 + 0, 0.001 * j, (r() - 0.5) * 0.3 + j * 0.04); m.userData = { k, ph: r() * 6, base: 0.7 + r() * 0.6 }; m.castShadow = false; g.add(m); flames.push(m); }); }
  return { group: g, flames };
};
export const poseFire = (fr: Fire, f: number, amt: number) => {
  fr.group.visible = amt > 0.01;
  fr.flames.forEach((m, i) => { const u = m.userData as { k: number; ph: number; base: number }, fl = 1 + 0.18 * Math.sin(f * 0.6 + u.ph + i) + 0.1 * Math.sin(f * 1.3 + u.ph * 2); m.scale.set(u.k * amt, u.k * u.base * amt * fl, u.k * amt); m.rotation.z = Math.sin(f * 0.27 + u.ph) * 0.12; });
};
export type Smoke = { mesh: THREE.InstancedMesh; seeds: { per: number; off: number; dx: number; dz: number; k: number }[] };
export const smoke = (n: number, color: string, seed: number): Smoke => {
  const r = rand(seed), m = new THREE.InstancedMesh(gk("puff", () => new THREE.IcosahedronGeometry(1, 3)), new THREE.MeshStandardMaterial({ color, roughness: 1, transparent: true, opacity: 0.62, depthWrite: false, emissive: color, emissiveIntensity: 0.35 }), n);
  m.castShadow = false; m.receiveShadow = false;
  return { mesh: m, seeds: Array.from({ length: n }, () => ({ per: 70 + r() * 40, off: r() * 200, dx: (r() - 0.5) * 0.8, dz: (r() - 0.5) * 0.8, k: 0.7 + r() * 0.6 })) };
};
/** puffs rise from `from` (world), drift by `wind`, grow; amt 0 hides them */
export const poseSmoke = (sm: Smoke, f: number, from: THREE.Vector3, amt: number, height = 4, size = 0.5, wind = 0.6, span = 0.8) => {
  sm.seeds.forEach((s, i) => { const t = ((f + s.off) % s.per) / s.per, k = amt <= 0 ? 0 : Math.sin(Math.min(1, t * 4) * Math.PI / 2) * (1 - Math.pow(t, 3)) * amt;
    _p.set(from.x + s.dx * span * (0.6 + t * 0.5) + t * wind * height * 0.5, from.y + t * height * Math.min(1, amt * 1.5), from.z + s.dz * (0.3 + t)); _s.setScalar(Math.max(0.0001, size * s.k * (0.4 + t * 1.6) * k)); _q.setFromEuler(_e.set(t * 2 + i, t * 3, 0)); _m4.compose(_p, _q, _s); sm.mesh.setMatrixAt(i, _m4); });
  sm.mesh.instanceMatrix.needsUpdate = true;
};

// ---------------------------------------------------------------- people (toy figures)
export type Person = { skirt: THREE.Group; root: THREE.Group; body: THREE.Group; head: THREE.Group; armL: THREE.Group; armR: THREE.Group; legL: THREE.Group; legR: THREE.Group; shinL: THREE.Group; shinR: THREE.Group; mouth?: THREE.Mesh; eyes: THREE.Mesh[]; hipY: number; handR: THREE.Group };
type Spec = { h: number; head: number; torso: string; legs: string; shoes: string; skin: string; arms?: string; kind: "dadaji" | "kid" | "grandson" };
const limbG = (r: number, len: number, upper: string, lower: string, hand: string, sleeve = 0.55) => {
  const g = new THREE.Group(), up = mesh(capGeo(r * 1.08, len * sleeve), mat(upper)); up.position.y = -(len * sleeve) / 2 - r * 0.3; g.add(up);
  const lo = mesh(capGeo(r * 0.92, len * (1 - sleeve)), mat(lower)); lo.position.y = -len * sleeve - (len * (1 - sleeve)) / 2 - r * 0.2; g.add(lo);
  const hnd = new THREE.Group(); hnd.position.y = -len - r * 0.6; const hm = mesh(sphGeo(r * 1.15, 16, 12), mat(hand)); hnd.add(hm); g.add(hnd); g.userData.hand = hnd;
  return g;
};
export const person = (sp: Spec): Person => {
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const S = sp.h / 1.75, hipY = 0.52 * S;
  // legs: thigh and shin, so a figure can sit
  const mkLeg = (x: number) => { const leg = new THREE.Group(); leg.position.set(x, hipY, 0); const th = mesh(capGeo(0.085 * S, 0.16 * S), mat(sp.legs)); th.position.y = -0.13 * S; leg.add(th); const shin = new THREE.Group(); shin.position.y = -0.27 * S; leg.add(shin); const sh = mesh(capGeo(0.08 * S, 0.14 * S), mat(sp.kind === "kid" ? sp.skin : sp.legs)); sh.position.y = -0.1 * S; shin.add(sh); const foot = mesh(rboxGeo(0.13 * S, 0.07 * S, 0.22 * S, 0.03 * S), mat(sp.shoes)); foot.position.set(0, -0.215 * S, 0.04 * S); shin.add(foot); body.add(leg); return [leg, shin] as const; };
  const [legL, shinL] = mkLeg(-0.1 * S), [legR, shinR] = mkLeg(0.1 * S);
  // torso: a lathe, tapered to the shoulders; a kurta runs long, a tee stops at the hip
  const long = sp.kind === "dadaji";
  const prof = (long ? [[0, 0.3], [0.25, 0.3], [0.27, 0.36], [0.25, 0.62], [0.23, 0.86], [0.2, 0.98], [0.12, 1.04], [0, 1.05]] : [[0, 0.46], [0.22, 0.46], [0.235, 0.52], [0.23, 0.72], [0.22, 0.9], [0.19, 1.0], [0.11, 1.04], [0, 1.05]]).map(([x, y]) => new THREE.Vector2(x * S, y * S));
  const upper = prof.filter((v) => v.y >= 0.5 * S - 1e-6 || v.x === 0), torso = mesh(gk(`lathe${sp.kind}${S}`, () => new THREE.LatheGeometry(long ? [new THREE.Vector2(0, 0.5 * S), new THREE.Vector2(0.255 * S, 0.5 * S), ...upper.slice(1).filter((v) => v.y > 0.5 * S)] : prof, 32)), mat(sp.torso)); torso.scale.z = 0.82; body.add(torso);
  const skirt = new THREE.Group(); skirt.position.y = 0.55 * S; body.add(skirt);
  if (long) { const sk = mesh(gk(`skirt${S}`, () => new THREE.LatheGeometry([[0, 0.3], [0.25, 0.3], [0.27, 0.36], [0.255, 0.48], [0.24, 0.58], [0, 0.58]].map(([x, y]) => new THREE.Vector2(x * S, (y - 0.55) * S)), 32)), mat(sp.torso)); sk.scale.z = 0.82; skirt.add(sk); }
  else { const band = mesh(gk(`band${sp.kind}${S}`, () => new THREE.CylinderGeometry(0.222 * S, 0.226 * S, 0.1 * S, 24)), mat(sp.kind === "kid" ? sp.legs : C3.charcoal)); band.scale.z = 0.82; band.position.y = -0.05 * S; skirt.add(band); }
  // arms
  const armR0 = 0.055 * S, aLen = 0.5 * S, sleeve = sp.kind === "dadaji" ? 0.78 : 0.32;
  const armL = limbG(armR0, aLen, sp.arms ?? sp.torso, sp.kind === "dadaji" ? sp.torso : sp.skin, sp.skin, sleeve); armL.position.set(-0.24 * S, 0.97 * S, 0); body.add(armL);
  const armR = limbG(armR0, aLen, sp.arms ?? sp.torso, sp.kind === "dadaji" ? sp.torso : sp.skin, sp.skin, sleeve); armR.position.set(0.24 * S, 0.97 * S, 0); body.add(armR);
  // head
  const head = new THREE.Group(); head.position.y = 1.06 * S; body.add(head);
  const HR = sp.head * S, hy = HR * 0.95;
  const neck = mesh(cylGeo(0.06 * S, 0.07 * S, 0.12 * S, 12), mat(C3.skinD)); neck.position.y = 0.03 * S; head.add(neck);
  const skull = mesh(sphGeo(HR), mat(sp.skin, { rough: 0.7 })); skull.position.y = hy; skull.scale.set(1, 1.05, 0.95); head.add(skull);
  [-1, 1].forEach((s) => { const ear = mesh(sphGeo(HR * 0.2, 12, 10), mat(C3.skinD)); ear.position.set(s * HR * 0.95, hy - HR * 0.02, 0); ear.scale.set(0.6, 1, 0.8); head.add(ear); });
  const nose = mesh(sphGeo(HR * 0.14, 12, 10), mat(C3.skinD)); nose.position.set(0, hy - HR * 0.12, HR * 0.92); nose.scale.set(1, 1.1, 0.9); head.add(nose);
  const eyes: THREE.Mesh[] = []; [-1, 1].forEach((s) => { const e = mesh(sphGeo(HR * 0.1, 12, 10), mat("#141414", { rough: 0.3 }), false); e.position.set(s * HR * 0.34, hy + HR * 0.05, HR * 0.875); e.scale.set(0.9, 1.15, 0.6); head.add(e); eyes.push(e);
    const hl = mesh(sphGeo(HR * 0.03, 8, 6), glowMat("#FFFFFF"), false); hl.position.set(s * HR * 0.34 + HR * 0.03, hy + HR * 0.1, HR * 0.94); head.add(hl); });
  let mouth: THREE.Mesh | undefined;
  if (sp.kind === "dadaji") {
    // beard: the lower half of a sphere, pulled down and forward; a moustache of two lobes; white brows
    const bg = gk(`beard${S}`, () => new THREE.SphereGeometry(HR, 28, 16, Math.PI / 2 - 1.9, 3.8, Math.PI * 0.55, Math.PI * 0.45));
    const beard = mesh(bg, mat(C3.beard, { rough: 0.95 })); beard.position.set(0, hy - HR * 0.02, 0); beard.scale.set(1.03, 1.4, 1.03); head.add(beard);
    [-1, 1].forEach((s) => { const mo = mesh(sphGeo(HR * 0.2, 14, 10), mat(C3.beard, { rough: 0.95 })); mo.position.set(s * HR * 0.17, hy - HR * 0.29, HR * 0.97); mo.scale.set(1.5, 0.7, 0.8); mo.rotation.z = s * -0.25; head.add(mo);
      const br = mesh(rboxGeo(HR * 0.34, HR * 0.09, HR * 0.1, HR * 0.04), mat(C3.beard)); br.position.set(s * HR * 0.36, hy + HR * 0.22, HR * 0.86); br.rotation.z = s * -0.12; head.add(br); });
    mouth = mesh(sphGeo(HR * 0.13, 12, 10), mat("#5A2E22")); mouth.position.set(0, hy - HR * 0.45, HR * 0.99); mouth.scale.set(1.3, 0.2, 0.5); head.add(mouth);
    // turban: a dome wound with bands that cross to a peak over the brow
    const dome = mesh(gk(`tdome${S}`, () => new THREE.SphereGeometry(HR * 1.04, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.5)), mat(C3.turban, { rough: 0.9 })); dome.position.set(0, hy + HR * 0.35, -HR * 0.02); dome.scale.set(1.0, 1.1, 1.02); head.add(dome);
    [[0.5, 1.05], [0.67, 1.01], [0.84, 0.93]].forEach(([y, r], i) => { const band = mesh(gk(`tband${S}${i}`, () => new THREE.TorusGeometry(HR * r, HR * 0.12, 10, 32)), mat(i % 2 ? "#E9E3D4" : C3.turban, { rough: 0.9 })); band.rotation.x = Math.PI / 2 + 0.08 + i * 0.1; band.rotation.y = (i - 1) * 0.22; band.position.set(0, hy + HR * y, -HR * 0.02); head.add(band); });
  } else {
    const hairG = gk(`hair${sp.kind}${S}`, () => new THREE.SphereGeometry(HR * 1.05, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.5));
    const hair = mesh(hairG, mat(C3.hair, { rough: 0.8 })); hair.position.set(0, hy + HR * 0.05, -HR * 0.06); hair.rotation.x = -0.25; head.add(hair);
    const fringe = mesh(rboxGeo(HR * 1.3, HR * 0.28, HR * 0.4, HR * 0.12), mat(C3.hair)); fringe.position.set(-HR * 0.1, hy + HR * 0.5, HR * 0.7); fringe.rotation.set(-0.6, 0, -0.18); head.add(fringe);
    [-1, 1].forEach((s) => { const br = mesh(rboxGeo(HR * 0.3, HR * 0.07, HR * 0.08, HR * 0.03), mat(C3.hair)); br.position.set(s * HR * 0.34, hy + HR * 0.22, HR * 0.86); head.add(br); });
    if (sp.kind === "grandson") { const st = mesh(gk(`stub${S}`, () => new THREE.SphereGeometry(HR * 1.0, 28, 14, 0, Math.PI * 2, Math.PI * 0.6, Math.PI * 0.3)), mat("#4A362C", { rough: 1 })); st.position.set(0, hy - HR * 0.02, HR * 0.02); st.scale.set(1.02, 1.1, 1.02); head.add(st); }
    mouth = mesh(sphGeo(HR * 0.13, 12, 10), mat("#5A2E22")); mouth.position.set(0, hy - HR * 0.45, HR * (sp.kind === "grandson" ? 0.97 : 0.88)); mouth.scale.set(1.2, 0.25, 0.5); head.add(mouth);
  }
  return { skirt, root, body, head, armL, armR, legL, legR, shinL, shinR, mouth, eyes, hipY, handR: armR.userData.hand as THREE.Group };
};
export const dadaji = () => person({ kind: "dadaji", h: 1.78, head: 0.2, torso: C3.kurta, legs: C3.pyjama, shoes: C3.sole, skin: C3.skin });
export const kid = () => person({ kind: "kid", h: 1.12, head: 0.2, torso: C3.kidTee, legs: C3.kidShort, shoes: C3.charcoal, skin: C3.skin });
export const grandson = () => person({ kind: "grandson", h: 1.78, head: 0.19, torso: C3.tee, legs: C3.jeans, shoes: C3.paper, skin: C3.skin });
export type PoseOpts = { armL?: [number, number]; armR?: [number, number]; sit?: number; headTurn?: number; headTilt?: number; nod?: number; lean?: number; mouth?: number; blink?: boolean; bob?: number };
/** pose a figure: arms as [forward, out] radians; sit 0..1 bends hips and knees */
export const posePerson = (p: Person, o: PoseOpts) => {
  const [lf, lo] = o.armL ?? [0, 0.12], [rf, ro] = o.armR ?? [0, 0.12];
  p.armL.rotation.set(-lf, 0, -lo); p.armR.rotation.set(-rf, 0, ro);
  const sit = o.sit ?? 0; p.legL.rotation.x = p.legR.rotation.x = -sit * Math.PI / 2; p.shinL.rotation.x = p.shinR.rotation.x = sit * Math.PI / 2;
  p.body.position.y = o.bob ?? 0; p.skirt.rotation.x = -sit * Math.PI * 0.46; p.body.rotation.x = o.lean ?? 0;
  p.head.rotation.set(o.nod ?? 0, o.headTurn ?? 0, o.headTilt ?? 0);
  if (p.mouth) p.mouth.scale.y = 0.2 + (o.mouth ?? 0) * 0.9;
  p.eyes.forEach((e) => (e.scale.y = o.blink ? 0.12 : 1.15));
};

// ---------------------------------------------------------------- props
export const bale = (seed = 1) => {
  const g = new THREE.Group(), tex = strawTex(C3.straw, C3.strawD, seed);
  const b = mesh(rboxGeo(0.9, 0.5, 0.5, 0.07), texMat(tex)); b.position.y = 0.25; b.receiveShadow = true; g.add(b);
  [-0.22, 0.22].forEach((x) => { const t = mesh(rboxGeo(0.04, 0.53, 0.53, 0.015), mat(C3.forest2)); t.position.set(x, 0.25, 0); g.add(t); });
  return g;
};
export const windrow = (len: number, seed = 2) => { const m = mesh(capGeo(0.3, len), texMat(strawTex(C3.straw, C3.strawD, seed))); m.rotation.z = Math.PI / 2; m.scale.set(0.75, 1, 1.2); m.position.y = 0.14; m.receiveShadow = true; return m; };
export const wheel = (r: number, w: number, rim = C3.harvest) => {
  const g = new THREE.Group(), spin = new THREE.Group(); g.add(spin);
  const tyre = mesh(gk(`tyre${r}${w}`, () => new THREE.TorusGeometry(r * 0.78, r * 0.24, 12, 32)), mat(C3.charcoal, { rough: 0.95 })); tyre.scale.z = w / (r * 0.48); spin.add(tyre);
  const lugG = rboxGeo(r * 0.16, r * 0.1, w * 0.95, r * 0.03); for (let i = 0; i < 14; i++) { const l = mesh(lugG, mat(C3.charcoal)); const a = (i / 14) * Math.PI * 2; l.position.set(Math.cos(a) * r * 1.0, Math.sin(a) * r * 1.0, 0); l.rotation.z = a; spin.add(l); }
  const disc = mesh(gk(`rim${r}${w}`, () => { const c = new THREE.CylinderGeometry(r * 0.6, r * 0.6, w * 0.7, 28); c.rotateX(Math.PI / 2); return c; }), mat(rim, { rough: 0.6 })); spin.add(disc);
  const hub = mesh(gk(`hub${r}${w}`, () => { const c = new THREE.CylinderGeometry(r * 0.22, r * 0.22, w * 0.9, 16); c.rotateX(Math.PI / 2); return c; }), mat(C3.forest)); spin.add(hub);
  for (let i = 0; i < 5; i++) { const n = mesh(sphGeo(r * 0.05, 8, 6), mat(C3.charcoal)); const a = (i / 5) * Math.PI * 2; n.position.set(Math.cos(a) * r * 0.38, Math.sin(a) * r * 0.38, w * 0.36); spin.add(n); }
  g.userData.spin = spin; return g;
};
/** tractor facing +x; origin on the ground between the axles */
export const tractor = () => {
  const g = new THREE.Group(), green = mat(C3.leaf, { rough: 0.55 }), dk = mat(C3.forest2, { rough: 0.6 });
  const hood = mesh(rboxGeo(1.5, 0.6, 0.75, 0.14), green); hood.position.set(0.55, 0.95, 0); g.add(hood);
  const stripe = mesh(rboxGeo(1.42, 0.08, 0.77, 0.03), mat(C3.harvest)); stripe.position.set(0.58, 1.1, 0); g.add(stripe);
  const grille = mesh(rboxGeo(0.12, 0.52, 0.62, 0.05), dk); grille.position.set(1.3, 0.93, 0); g.add(grille);
  [-0.2, 0.2].forEach((z) => { const l = mesh(cylGeo(0.07, 0.07, 0.06, 16), glowMat("#FFF6D8")); l.rotation.z = Math.PI / 2; l.position.set(1.37, 1.05, z); g.add(l); });
  const chassis = mesh(rboxGeo(2.1, 0.25, 0.6, 0.06), mat(C3.charcoal)); chassis.position.set(0.15, 0.58, 0); g.add(chassis);
  const seatBase = mesh(rboxGeo(0.7, 0.35, 0.9, 0.08), green); seatBase.position.set(-0.55, 0.8, 0); g.add(seatBase);
  const seat = mesh(rboxGeo(0.4, 0.1, 0.45, 0.04), mat(C3.charcoal)); seat.position.set(-0.6, 1.02, 0); g.add(seat);
  const back = mesh(rboxGeo(0.1, 0.4, 0.45, 0.04), mat(C3.charcoal)); back.position.set(-0.8, 1.2, 0); g.add(back);
  const col = mesh(cylGeo(0.03, 0.03, 0.5, 8), mat(C3.charcoal)); col.position.set(-0.15, 1.25, 0); col.rotation.z = 0.5; g.add(col);
  const sw = mesh(gk("steer", () => new THREE.TorusGeometry(0.16, 0.025, 8, 24)), mat(C3.charcoal)); sw.position.set(-0.27, 1.48, 0); sw.rotation.set(Math.PI / 2, 0.55, 0); g.add(sw);
  const pipe = mesh(cylGeo(0.05, 0.05, 0.7, 12), mat(C3.charcoal)); pipe.position.set(0.85, 1.55, 0.2); g.add(pipe);
  [[-1.1, 0.35], [-1.1, -0.35], [-0.15, 0.35], [-0.15, -0.35]].forEach(([x, z]) => { const p = mesh(cylGeo(0.03, 0.03, 1.3, 8), mat(C3.charcoal)); p.position.set(x, 1.65, z); g.add(p); });
  const roof = mesh(rboxGeo(1.25, 0.1, 1.0, 0.04), mat(C3.harvest, { rough: 0.6 })); roof.position.set(-0.62, 2.32, 0); g.add(roof);
  // fenders over the big wheels
  [-1, 1].forEach((s) => { const fd = mesh(gk("fender", () => new THREE.TorusGeometry(0.66, 0.1, 8, 24, Math.PI)), green); fd.scale.z = 2.2; fd.position.set(-0.55, 0.62, s * 0.55); g.add(fd); });
  const wheels: THREE.Group[] = [];
  [-1, 1].forEach((s) => { const w = wheel(0.62, 0.32); w.position.set(-0.55, 0.62, s * 0.58); g.add(w); wheels.push(w); const fw = wheel(0.34, 0.2); fw.position.set(1.0, 0.34, s * 0.5); fw.userData.r = 0.34; g.add(fw); wheels.push(fw); });
  wheels.forEach((w, i) => (w.userData.r = i % 2 ? 0.34 : 0.62));
  const seatAt = new THREE.Group(); seatAt.position.set(-0.6, 1.07, 0); g.add(seatAt);
  g.userData = { wheels, seatAt, exhaust: new THREE.Vector3(0.85, 1.95, 0.2) };
  return g;
};
export const spinWheels = (g: THREE.Object3D, dist: number) => (g.userData.wheels as THREE.Group[]).forEach((w) => ((w.userData.spin as THREE.Group).rotation.z = -dist / (w.userData.r as number)));
export const baler = () => {
  const g = new THREE.Group(), y = mat(C3.harvest, { rough: 0.6 });
  const box = mesh(rboxGeo(1.4, 0.8, 0.9, 0.12), y); box.position.set(0, 0.85, 0); g.add(box);
  [0.62, 0.95].forEach((yy) => { const s = mesh(rboxGeo(1.42, 0.07, 0.92, 0.02), mat(C3.forest)); s.position.set(0, yy, 0); g.add(s); });
  const pick = mesh(rboxGeo(0.4, 0.3, 1.0, 0.08), mat(C3.charcoal)); pick.position.set(0.75, 0.3, 0); g.add(pick);
  const chute = mesh(rboxGeo(0.5, 0.08, 0.6, 0.03), mat(C3.forest2)); chute.position.set(-0.85, 0.42, 0); chute.rotation.z = 0.35; g.add(chute);
  const bar = mesh(rboxGeo(0.8, 0.08, 0.08, 0.03), mat(C3.charcoal)); bar.position.set(1.0, 0.6, 0); g.add(bar);
  const wheels: THREE.Group[] = []; [-1, 1].forEach((s) => { const w = wheel(0.3, 0.18, C3.metal); w.position.set(-0.1, 0.3, s * 0.55); w.userData.r = 0.3; g.add(w); wheels.push(w); });
  g.userData = { wheels }; return g;
};
/** goods truck facing +x, loaded with `load` bales on the cargo bed */
export const truck = () => {
  const g = new THREE.Group();
  const bed = mesh(rboxGeo(2.4, 0.9, 1.3, 0.08), mat(C3.harvest, { rough: 0.6 })); bed.position.set(-0.5, 1.05, 0); g.add(bed);
  const band = mesh(rboxGeo(2.42, 0.14, 1.32, 0.03), mat(C3.forest)); band.position.set(-0.5, 0.82, 0); g.add(band);
  const cab = mesh(rboxGeo(1.0, 1.1, 1.25, 0.18), mat(C3.leaf, { rough: 0.55 })); cab.position.set(1.25, 1.1, 0); g.add(cab);
  const ws = mesh(rboxGeo(0.06, 0.45, 1.0, 0.03), mat("#BFE0E8", { rough: 0.2 })); ws.position.set(1.76, 1.35, 0); g.add(ws);
  [-1, 1].forEach((s) => { const w = mesh(rboxGeo(0.5, 0.4, 0.04, 0.02), mat("#BFE0E8", { rough: 0.2 })); w.position.set(1.25, 1.35, s * 0.63); g.add(w); });
  const ch = mesh(rboxGeo(3.6, 0.22, 1.0, 0.05), mat(C3.charcoal)); ch.position.set(0, 0.5, 0); g.add(ch);
  [-1, 1].forEach((s) => { const tl = mesh(rboxGeo(0.05, 0.12, 0.2, 0.02), glowMat("#FF5A3C")); tl.position.set(-1.72, 0.8, s * 0.5); g.add(tl); });
  const wheels: THREE.Group[] = []; [[-1.2], [-0.4], [1.25]].forEach(([x]) => [-1, 1].forEach((s) => { const w = wheel(0.36, 0.24, C3.metal); w.position.set(x, 0.36, s * 0.6); w.userData.r = 0.36; g.add(w); wheels.push(w); }));
  const load = new THREE.Group(); [[-1.2, 0], [-0.3, 0], [0.5, 0], [-0.8, 1], [0.1, 1]].forEach(([x, row], i) => { const b = bale(30 + i); b.position.set(x, 1.5 + row * 0.5, 0); b.scale.setScalar(1.0); b.rotation.y = Math.PI / 2 * 0; load.add(b); }); g.add(load);
  g.userData = { wheels, load }; return g;
};
export const gear = (r: number, teeth: number, depth: number, color: string) => {
  const s = new THREE.Shape(), n = teeth * 4; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, rr = (i % 4 < 2) ? r : r * 0.8; const x = Math.cos(a) * rr, y = Math.sin(a) * rr; if (i) s.lineTo(x, y); else s.moveTo(x, y); }
  const hole = new THREE.Path(); hole.absarc(0, 0, r * 0.25, 0, Math.PI * 2, true); s.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelSize: r * 0.04, bevelThickness: r * 0.04, bevelSegments: 2 }); geo.center();
  return mesh(geo, mat(color, { rough: 0.55 }));
};
/** pellet plant: building, hopper, chimney, gears on the front, a chute; origin at the front-centre on the ground */
export const plant = () => {
  const g = new THREE.Group();
  const bld = mesh(rboxGeo(3.0, 2.4, 2.2, 0.14), mat(C3.paper, { rough: 0.85 })); bld.position.set(0, 1.2, -1.1); bld.receiveShadow = true; g.add(bld);
  const roof = mesh(rboxGeo(3.3, 0.24, 2.5, 0.08), mat(C3.forest, { rough: 0.7 })); roof.position.set(0, 2.5, -1.1); g.add(roof);
  const chim = mesh(cylGeo(0.22, 0.26, 2.2, 20), mat(C3.forest, { rough: 0.7 })); chim.position.set(1.0, 3.6, -1.6); g.add(chim);
  const cb = mesh(cylGeo(0.235, 0.235, 0.18, 20), mat(C3.harvest)); cb.position.set(1.0, 4.2, -1.6); g.add(cb);
  const hop = mesh(cylGeo(0.6, 0.2, 0.9, 6), mat(C3.metal, { rough: 0.5, flat: true })); hop.position.set(-0.8, 3.1, -1.2); g.add(hop);
  const door = mesh(rboxGeo(0.7, 1.1, 0.1, 0.04), mat(C3.forest)); door.position.set(-0.9, 0.55, 0.01); g.add(door);
  const win = mesh(rboxGeo(0.6, 0.45, 0.08, 0.03), mat("#BFE0E8", { rough: 0.2 })); win.position.set(0.95, 1.75, 0.01); g.add(win);
  const g1 = gear(0.45, 10, 0.12, C3.harvest); g1.position.set(0.1, 1.45, 0.06); g.add(g1);
  const g2 = gear(0.28, 8, 0.12, C3.forest2); g2.position.set(0.72, 1.0, 0.06); g.add(g2);
  const chute = mesh(rboxGeo(0.9, 0.12, 0.45, 0.04), mat(C3.metal)); chute.position.set(1.65, 0.75, 0.2); chute.rotation.z = -0.55; g.add(chute);
  const sign = mesh(rboxGeo(1.6, 0.36, 0.06, 0.04), mat(C3.forest)); sign.position.set(0, 2.08, 0.02); g.add(sign);
  g.userData = { g1, g2, chimneyTop: new THREE.Vector3(1.0, 4.75, -1.6), chuteEnd: new THREE.Vector3(2.05, 0.45, 0.2) };
  return g;
};
export const pelletHeap = (n: number, seed: number) => {
  const r = rand(seed), m = new THREE.InstancedMesh(gk("pellet", () => { const c = new THREE.CylinderGeometry(0.035, 0.035, 0.12, 8); c.rotateZ(Math.PI / 2); return c; }), mat("#A8742A", { rough: 0.7 }), n);
  const spots = Array.from({ length: n }, () => { const a = r() * Math.PI * 2, d = Math.sqrt(r()); return { a, d, ry: r() * 6.28, rz: r() * 6.28, c: r() }; });
  spots.forEach((s, i) => m.setColorAt(i, _col.set(["#B9852F", "#A8742A", "#C99640"][Math.floor(s.c * 3)])));
  m.castShadow = true; m.userData.spots = spots; return m;
};
/** grow the heap: amt 0..1; radius rad */
export const poseHeap = (m: THREE.InstancedMesh, amt: number, rad: number) => {
  const spots = m.userData.spots as { a: number; d: number; ry: number; rz: number }[], n = spots.length, h = rad * 0.7 * amt, R = rad * (0.4 + 0.6 * amt);
  spots.forEach((s, i) => { const on = i < n * amt; const x = Math.cos(s.a) * s.d * R, z = Math.sin(s.a) * s.d * R, y = h * (1 - s.d * s.d) + 0.03; _p.set(x, y, z); _q.setFromEuler(_e.set(0, s.ry, s.rz)); _s.setScalar(on ? 1 : 0.0001); _m4.compose(_p, _q, _s); m.setMatrixAt(i, _m4); });
  m.instanceMatrix.needsUpdate = true;
};
export const house = (w: number, h: number, d: number, seed = 1) => {
  const g = new THREE.Group(), r = rand(seed);
  const wall = mesh(rboxGeo(w, h, d, 0.08), mat(r() > 0.5 ? C3.wall : "#E8CFA6", { rough: 0.9 })); wall.position.y = h / 2; wall.receiveShadow = true; g.add(wall);
  const roof = mesh(rboxGeo(w + 0.2, 0.18, d + 0.2, 0.06), mat(C3.roof)); roof.position.y = h + 0.05; g.add(roof);
  const par = mesh(rboxGeo(w + 0.2, 0.22, 0.12, 0.04), mat(C3.roof)); par.position.set(0, h + 0.2, d / 2 + 0.04); g.add(par);
  const door = mesh(rboxGeo(w * 0.24, h * 0.58, 0.1, 0.05), mat("#3A2E26")); door.position.set(w * 0.12, h * 0.29, d / 2 + 0.01); g.add(door);
  const win = mesh(rboxGeo(w * 0.18, w * 0.18, 0.08, 0.03), mat("#4E5A55")); win.position.set(-w * 0.25, h * 0.62, d / 2 + 0.01); g.add(win);
  const step = mesh(rboxGeo(w * 0.5, 0.1, 0.3, 0.03), mat("#CDB58C")); step.position.set(w * 0.12, 0.05, d / 2 + 0.15); step.receiveShadow = true; g.add(step);
  g.userData = { door, win, front: d / 2 }; return g;
};
export const diya = () => {
  const g = new THREE.Group();
  const bowl = mesh(gk("diya", () => new THREE.SphereGeometry(0.08, 16, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2)), mat("#C86A3A")); bowl.rotation.x = 0; bowl.position.y = 0.08; bowl.scale.set(1.2, 0.8, 1); g.add(bowl);
  const fl = mesh(gk("dflame", () => { const c = new THREE.SphereGeometry(0.035, 10, 8); c.scale(1, 2.2, 1); c.translate(0, 0.1, 0); return c; }), glowMat("#FFC44D"), false); fl.position.y = 0.06; g.add(fl);
  const halo = new THREE.Mesh(sphGeo(0.12, 12, 8), new THREE.MeshBasicMaterial({ color: "#FFB347", transparent: true, opacity: 0.25, depthWrite: false, toneMapped: false })); halo.position.y = 0.17; g.add(halo);
  const pl = new THREE.PointLight("#FFB056", 0, 3, 2); pl.position.y = 0.3; g.add(pl);
  g.userData = { fl, pl, halo }; return g;
};
export const tree = (seed = 1, s = 1) => {
  const g = new THREE.Group(), r = rand(seed);
  const trunk = mesh(cylGeo(0.12, 0.2, 1.6, 10), mat(C3.wood)); trunk.position.y = 0.8; g.add(trunk);
  const crown = new THREE.Group(); crown.position.y = 2.0; g.add(crown);
  for (let i = 0; i < 7; i++) { const b = mesh(gk(`blob${i % 3}`, () => new THREE.IcosahedronGeometry(1, 1)), mat(i % 3 ? C3.leaf : "#3E9A5C", { flat: true, rough: 0.85 })); const k = 0.6 + r() * 0.45; b.scale.setScalar(k); b.position.set((r() - 0.5) * 1.4, (r() - 0.3) * 0.9, (r() - 0.5) * 1.0); crown.add(b); }
  g.scale.setScalar(s); g.userData.crown = crown; return g;
};
export const charpai = (w = 2.1, d = 1.0, h = 0.45) => {
  const g = new THREE.Group(), wd = mat(C3.wood, { rough: 0.7 });
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([sx, sz]) => { const l = mesh(cylGeo(0.05, 0.06, 0.45, 10), wd); l.scale.y = h / 0.45; l.position.set(sx * (w / 2 - 0.06), h / 2, sz * (d / 2 - 0.06)); g.add(l); });
  [[0, d / 2 - 0.05, w, 0.08], [0, -(d / 2 - 0.05), w, 0.08]].forEach(([x, z, L]) => { const b = mesh(rboxGeo(L, 0.08, 0.08, 0.03), wd); b.position.set(x, h, z); g.add(b); });
  [-1, 1].forEach((s) => { const b = mesh(rboxGeo(0.08, 0.08, d, 0.03), wd); b.position.set(s * (w / 2 - 0.05), h, 0); g.add(b); });
  const web = mesh(rboxGeo(w - 0.12, 0.04, d - 0.12, 0.015), texMat(strawTex("#EAD9B0", "#C9AF7E", 77))); web.position.y = h; g.add(web);
  return g;
};
export const pillar = () => { const g = new THREE.Group(); const p = mesh(rboxGeo(0.6, 2.2, 0.6, 0.05), texMat(strawTex(C3.brick, "#A85A3A", 12))); p.position.y = 1.1; g.add(p); const cap = mesh(rboxGeo(0.75, 0.16, 0.75, 0.04), mat("#E5D3B0")); cap.position.y = 2.28; g.add(cap); return g; };
export const farmPin = (seed: number) => { const g = new THREE.Group(); const d = mesh(cylGeo(0.42, 0.46, 0.14, 28), mat(C3.harvest, { rough: 0.6 })); d.position.y = 0.07; g.add(d); const b = bale(seed); b.scale.setScalar(0.5); b.position.y = 0.14; g.add(b); g.userData.disc = d; return g; };
export const factoryPin = () => { const g = new THREE.Group(); const base = mesh(cylGeo(0.5, 0.54, 0.14, 28), mat(C3.forest, { rough: 0.6 })); base.position.y = 0.07; g.add(base); const b = mesh(rboxGeo(0.55, 0.38, 0.4, 0.05), mat(C3.paper)); b.position.y = 0.33; g.add(b); const r = mesh(rboxGeo(0.62, 0.07, 0.46, 0.02), mat(C3.forest2)); r.position.y = 0.55; g.add(r); const c = mesh(cylGeo(0.06, 0.07, 0.45, 12), mat(C3.forest2)); c.position.set(0.16, 0.7, -0.08); g.add(c); g.userData.top = new THREE.Vector3(0.16, 0.95, -0.08); return g; };
export { at };
