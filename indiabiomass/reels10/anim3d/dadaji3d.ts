// DADAJI VS ME, in 3D. A toy-diorama telling of the IndiaBiomass reel: the same voice, cues and cut
// points as the flat version (reel10), rebuilt as miniature sets in three.js. Ten sets, one per phrase
// group; every moving value is set from the frame. 2D layers on top: the year pill, the speech bubble,
// the "2 HRS" pill, the stamp, the map titles and the captions.
import * as THREE from "three";
import type { Ctx, Env } from "./core";
import type { Film, Shot } from "./film";
import { clamp, lerp } from "./gallery";
import data from "./dadajiData.json";
import { K, caption, ease, ramp, rr, circ, poly, fill, bale as bale2d, type Cue } from "./ibKit";
import { draw3d, memo, rand } from "../three-core/stage";
import { place, look, screenPx, type V3 } from "../three-core/camera";
import { grain, vignette } from "../three-core/look";
import {
  C3, mat, glowMat, rboxGeo, sphGeo, cylGeo, mesh, skyDome, setSky, lights, groundPlane, hill, cloud, paddyField, poseCrop, stubbleField, fire, poseFire, smoke, poseSmoke,
  dadaji, kid, grandson, posePerson, bale, windrow, tractor, spinWheels, baler, truck, plant, pelletHeap, poseHeap, house, diya, tree, charpai, pillar, farmPin, factoryPin,
  type Fire, type Smoke, type Person, type Lights,
} from "../three-core/ib3d";

const CUES = (data as { cues: Cue[] }).cues;
const FIN = 1182;
const TAU = Math.PI * 2;
const col = (a: string, b: string, t: number) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), clamp(t)).getHexString();
const talk = (f: number, a: number, b: number) => (f < a || f > b ? 0 : 0.35 + 0.65 * Math.abs(Math.sin(f * 0.55)) * Math.abs(Math.sin(f * 0.23 + 1)));
const pulse = (f: number, at: number[], len: number) => at.reduce((m, t0) => Math.max(m, f >= t0 && f < t0 + len ? Math.sin(Math.PI * (f - t0) / len) : 0), 0);
const blinkAt = (f: number, per: number, off = 0) => (f + off) % per > per - 5;
const lerpV = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

// ---------------------------------------------------------------- a set: scene, camera, sky, light, fog
type Set = { scene: THREE.Scene; cam: THREE.PerspectiveCamera; dome: THREE.Mesh; L: Lights; fog: THREE.Fog };
const set = (shadow: number, fogC = "#DDEFF5", near = 20, far = 90): Set => {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(35, 1080 / 1920, 0.1, 600), dome = skyDome(), L = lights(shadow), fog = new THREE.Fog(fogC, near, far);
  scene.add(dome, L.group); scene.fog = fog; return { scene, cam, dome, L, fog };
};
type Mood = { top: string; hz: string; fog: string; near: number; far: number; sun: string; sunI: number; skyC: string; gnd: string; skyI: number; fillI?: number };
const applyMood = (s: Set, m: Mood, sunDir: V3, at: V3) => {
  setSky(s.dome, m.top, m.hz); s.dome.position.copy(s.cam.position);
  s.fog.color.set(m.fog); s.fog.near = m.near; s.fog.far = m.far;
  s.L.sun.color.set(m.sun); s.L.sun.intensity = m.sunI; s.L.sky.color.set(m.skyC); s.L.sky.groundColor.set(m.gnd); s.L.sky.intensity = m.skyI; s.L.fill.intensity = m.fillI ?? 0.4;
  s.L.sun.target.position.set(at[0], at[1], at[2]); s.L.sun.position.set(at[0] + sunDir[0] * 20, at[1] + sunDir[1] * 20, at[2] + sunDir[2] * 20);
  s.L.fill.position.set(s.cam.position.x + 2, s.cam.position.y + 3, s.cam.position.z + 2); s.L.fill.target.position.set(at[0], at[1], at[2]);
};
const mixMood = (a: Mood, b: Mood, t: number): Mood => ({ top: col(a.top, b.top, t), hz: col(a.hz, b.hz, t), fog: col(a.fog, b.fog, t), near: lerp(a.near, b.near, t), far: lerp(a.far, b.far, t), sun: col(a.sun, b.sun, t), sunI: lerp(a.sunI, b.sunI, t), skyC: col(a.skyC, b.skyC, t), gnd: col(a.gnd, b.gnd, t), skyI: lerp(a.skyI, b.skyI, t), fillI: lerp(a.fillI ?? 0.4, b.fillI ?? 0.4, t) });
const DAY: Mood = { top: "#6FAEDD", hz: "#DCEEF3", fog: "#DCEEF3", near: 22, far: 95, sun: "#FFF1DA", sunI: 2.6, skyC: "#D8ECFF", gnd: "#8A7048", skyI: 1.15, fillI: 0.45 };
const DUSK: Mood = { top: "#7E9EC6", hz: "#F7C285", fog: "#F3C08A", near: 14, far: 70, sun: "#FFC98A", sunI: 2.2, skyC: "#F4D2B0", gnd: "#6B5235", skyI: 1.0, fillI: 0.35 };
const BURN: Mood = { top: "#8E8481", hz: "#E79A63", fog: "#C99A7A", near: 9, far: 55, sun: "#FFB06A", sunI: 1.5, skyC: "#D7B59A", gnd: "#5A4430", skyI: 0.9, fillI: 0.3 };
const SMOG: Mood = { top: "#8F8C88", hz: "#BDB5A8", fog: "#B3AA9C", near: 6, far: 44, sun: "#E8DCC8", sunI: 1.0, skyC: "#C9C2B6", gnd: "#6A5E4E", skyI: 1.0, fillI: 0.3 };
const LANE: Mood = { top: "#56586A", hz: "#A69684", fog: "#998C7D", near: 4, far: 26, sun: "#E3D4C2", sunI: 1.0, skyC: "#C3BAB0", gnd: "#5A4E40", skyI: 0.95, fillI: 0.35 };
const EVE: Mood = { top: "#8FB0C8", hz: "#F4CC95", fog: "#EFCFA0", near: 9, far: 48, sun: "#FFD49A", sunI: 2.4, skyC: "#F2DCC0", gnd: "#7A6040", skyI: 1.05, fillI: 0.4 };
const SUNSET: Mood = { top: "#5C7DAA", hz: "#F7A65E", fog: "#F0B07C", near: 12, far: 120, sun: "#FFB774", sunI: 2.3, skyC: "#F1C9A4", gnd: "#6E5236", skyI: 0.95, fillI: 0.35 };

/** seat a figure: hips on a surface at height y (thighs rest on it) */
const seatY = (p: Person, y: number) => y + p.hipY * 0.17 - p.hipY;
const torch = () => { const g = new THREE.Group(); const st = mesh(cylGeo(0.025, 0.03, 0.75, 8), mat(C3.wood)); st.position.set(0, 0, 0.3); st.rotation.x = Math.PI / 2; g.add(st);
  const wrap = mesh(cylGeo(0.06, 0.05, 0.14, 10), mat(C3.strawD)); wrap.position.set(0, 0, 0.66); wrap.rotation.x = Math.PI / 2; g.add(wrap);
  const fl = fire(1, 9); fl.group.position.set(0, 0.04, 0.68); fl.group.scale.setScalar(0.55); g.add(fl.group); g.rotation.x = 0.3; g.userData.fire = fl; return g; };
const sunDisc = (color: string, r: number) => { const g = new THREE.Group(); const d = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshBasicMaterial({ color, fog: false, toneMapped: false })); g.add(d);
  const h = new THREE.Mesh(new THREE.CircleGeometry(r * 2.2, 48), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.22, fog: false, toneMapped: false, depthWrite: false })); h.position.z = -0.1; g.add(h); return g; };
const scatterTrees = (g: THREE.Group, n: number, seed: number, zone: (r: () => number) => [number, number] | null, s0 = 1) => { const r = rand(seed); for (let i = 0; i < n; i++) { const p = zone(r); if (!p) continue; const t = tree(seed + i, s0 * (0.8 + r() * 0.5)); t.position.set(p[0], 0, p[1]); t.rotation.y = r() * TAU; g.add(t); } };

// ================================================================ A · My dadaji grew paddy for forty years (0-84)
const buildA = () => {
  const s = set(6, DAY.fog, 18, 75), g = s.scene, r = rand(11);
  g.add(groundPlane(400, "#6E9E4A"));
  const bund = mesh(rboxGeo(0.8, 0.2, 40, 0.06), mat("#A47A50", { rough: 0.95 })); bund.position.set(0, 0.03, -15); bund.receiveShadow = true; g.add(bund);
  const crop = paddyField(2400, () => { const x = (r() - 0.5) * 20, z = -26 + r() * 32; if (Math.abs(x) < 0.62) return null; return { x, z, s: 0.85 + r() * 0.35 }; }, 3); g.add(crop.mesh);
  [[-16, -48, 20, 7, "#7DAF74"], [14, -58, 24, 9, "#6C9F6A"], [-2, -78, 30, 10, "#8FB5A3"]].forEach(([x, z, rr, h, c], i) => { const m = hill(rr as number, h as number, c as string, 4 + i); m.position.set(x as number, -0.2, z as number); g.add(m); });
  const tg = new THREE.Group(); g.add(tg); scatterTrees(tg, 9, 40, (q) => [(q() - 0.5) * 50, -28 - q() * 14], 1.3);
  const clouds = [cloud(1, 2.2), cloud(2, 1.6), cloud(3, 2.6)]; clouds.forEach((c, i) => { c.position.set(-14 + i * 15, 16 + i * 3, -70 - i * 6); g.add(c); });
  const d = dadaji(); d.root.position.set(0, 0.13, 0); g.add(d.root);
  return { ...s, crop, d, clouds };
};
const shotA = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:A", buildA), t = ease.io(f / 84);
  place(S.cam, look(lerpV([1.0, 1.5, 5.4], [0.7, 1.4, 4.4], t), [0, 1.15, 0], 32), env);
  applyMood(S, DAY, [-0.55, 0.65, 0.5], [0, 0, -2]);
  const ripe = ease.io(ramp(f, 50, 82)); poseCrop(S.crop, f, C3.paddy, C3.gold, ripe);
  S.clouds.forEach((c, i) => (c.position.x = -14 + i * 15 + f * 0.02));
  posePerson(S.d, { armL: [0.05, 0.14], armR: [0.05, 0.14], blink: blinkAt(f, 70), headTilt: Math.sin(f * 0.04) * 0.03, bob: Math.sin(f * 0.08) * 0.004, mouth: 0 });
  S.d.root.rotation.y = -0.12;
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {
    const yr = Math.max(1, Math.round(lerp(1, 40, ease.io(ramp(f, 48, 80))))), vis = ease.back(ramp(f, 44, 52));
    if (vis > 0) { ctx.save(); ctx.translate(540, 300); ctx.scale(vis, vis); rr(ctx, -170, -62, 340, 124, 62); fill(ctx, K.forest); ctx.fillStyle = K.harvest; ctx.font = "800 26px Archivo"; ctx.textAlign = "center"; ctx.fillText("HARVEST", 0, -14); ctx.fillStyle = K.paper; ctx.font = "900 50px Archivo"; ctx.fillText(`NO. ${yr}`, 0, 38); ctx.restore(); }
  });
};

// ================================================================ B · every year after harvest, he set the straw on fire (84-221)
const ROWZ = [0.75, -0.9, -2.55, -4.2, -5.85], X0 = -0.45, X1 = 12;
const buildB = () => {
  const s = set(8, DUSK.fog, 14, 70), g = s.scene, r = rand(21);
  g.add(groundPlane(400, "#C9AC66"));
  g.add(stubbleField(5200, () => ({ x: -6 + r() * 20, z: -12 + r() * 17 }), 5));
  const rows = ROWZ.map((z, i) => { const w = windrow(X1 - X0, 30 + i); w.position.set((X0 + X1) / 2, 0, z); g.add(w);
    const fires: Fire[] = []; for (let x = X0 + 0.15; x < X1; x += 0.55) { const fr = fire(2, i * 100 + Math.round(x * 10)); fr.group.position.set(x, 0.12, z + (r() - 0.5) * 0.2); g.add(fr.group); fires.push(fr); }
    const sm = smoke(40, "#A8A29B", 70 + i); g.add(sm.mesh); return { fires, sm, z }; });
  const glow = new THREE.PointLight("#FF8A3D", 0, 16, 1.4); g.add(glow);
  [[-20, -60, 26, 7, "#8C9E78"], [18, -70, 30, 9, "#7E9374"]].forEach(([x, z, rr, h, c], i) => { const m = hill(rr as number, h as number, c as string, 9 + i); m.position.set(x as number, -0.2, z as number); g.add(m); });
  const tg = new THREE.Group(); g.add(tg); scatterTrees(tg, 8, 60, (q) => [-10 + q() * 40, -22 - q() * 10], 1.4);
  const sun = sunDisc("#FFE2A8", 5); sun.position.set(30, 9, -140); g.add(sun);
  const d = dadaji(); d.root.position.set(-1.4, 0, 0.75); d.root.rotation.y = Math.PI / 2 - 0.15; g.add(d.root);
  const tc = torch(); d.handR.add(tc);
  return { ...s, rows, glow, d, tc, sun };
};
const shotB = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:B", buildB), t = ease.io((f - 84) / 137), burn = ramp(f, 165, 221);
  place(S.cam, look(lerpV([-3.0, 1.5, 5.3], [-2.75, 1.42, 4.7], t), [-0.2, 0.85, -1.4], 38), env);
  S.sun.position.set(S.cam.position.x + 32, 9, S.cam.position.z - 140); S.sun.lookAt(S.cam.position);
  applyMood(S, mixMood(DUSK, BURN, ease.io(burn)), [-0.45, 0.35, -0.8], [1, 0, -1.5]);
  let sumFront = 0;
  S.rows.forEach((row, i) => {
    const t0 = 165 + i * 8, front = f < t0 ? X0 - 1 : lerp(X0, X1 + 0.5, ease.io(ramp(f, t0, t0 + 95)));
    row.fires.forEach((fr) => { const x = fr.group.position.x, lit = clamp((front - x) / 0.6), age = Math.max(0, front - x); poseFire(fr, f + i * 7 + x * 3, lit * lerp(0.95, 0.6, clamp(age / 4)) * (1 - i * 0.04)); });
    const burnt = Math.max(0, front - X0); poseSmoke(row.sm, f + i * 13, new THREE.Vector3(X0 + burnt / 2, 0.3, row.z), clamp(burnt / 2.5), 4.5, 0.38, 0.5, burnt);
    if (i === 0) sumFront = front;
  });
  S.glow.position.set(Math.max(X0, (X0 + sumFront) / 2), 1.0, -0.8); S.glow.intensity = 26 * clamp((sumFront - X0) / 2);
  // he raises the torch, then lowers it to the windrow and leans back
  const lift = ease.io(ramp(f, 100, 122)), lower = ease.io(ramp(f, 148, 166)), back = ease.io(ramp(f, 172, 200));
  const fwd = lerp(lerp(0.25, 0.95, lift), 0.18, lower), lean = lerp(0, 0.34, lower) * (1 - back * 0.8);
  posePerson(S.d, { armL: [0.08, 0.14], armR: [lerp(fwd, 0.45, back), 0.12], lean, nod: lean * 0.6, blink: blinkAt(f, 80), headTurn: -0.1 });
  poseFire(S.tc.userData.fire as Fire, f, clamp(ramp(f, 96, 110)));
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {});
};

// ================================================================ C1 · Everyone did. The sky stayed grey for weeks (221-321)
type Burn = { fires: Fire[]; sm: Smoke; t0: number; x: number; z: number };
const buildC1 = () => {
  const s = set(22, BURN.fog, 20, 90), g = s.scene, r = rand(31);
  g.add(groundPlane(500, "#B79C5E"));
  const pal = ["#D4B873", "#C8AB66", "#DCC27E", "#BFA35E", "#8DB86A", "#CDB16C"], N = 5, P = 3.6, burns: Burn[] = [];
  const order = [[1, 0], [-1, 1], [2, -2], [-2, -1], [0, -3], [-3, 2], [3, 1], [1, 3], [-2, 3], [3, -3], [-4, -2], [2, 4], [-1, -4], [4, 0]];
  for (let i = -N; i <= N; i++) for (let j = -N; j <= N; j++) {
    if (Math.abs(i) <= 0 && Math.abs(j) <= 0) continue; // the village
    const p = mesh(rboxGeo(P - 0.3, 0.08, P - 0.3, 0.04), mat(pal[Math.floor(r() * pal.length)], { rough: 0.95 }), false); p.position.set(i * P, 0.02, j * P); p.receiveShadow = true; g.add(p);
  }
  order.forEach(([i, j], k) => { const fires: Fire[] = []; for (let q = 0; q < 5; q++) { const fr = fire(2, 300 + k * 10 + q); fr.group.position.set(i * P - 1.3 + q * 0.65, 0.06, j * P + (r() - 0.5) * 0.8); fr.group.scale.setScalar(1.5); g.add(fr.group); fires.push(fr); }
    const sm = smoke(26, "#9A948D", 400 + k); g.add(sm.mesh); burns.push({ fires, sm, t0: 222 + k * 3.2, x: i * P, z: j * P }); });
  const v = new THREE.Group(); g.add(v); [[-0.9, -0.7, 0], [0.9, -0.6, 0.4], [-0.6, 0.9, -0.3], [1.0, 0.9, 0.2]].forEach(([x, z, ry], i) => { const h = house(1.2, 1.0, 1.0, 50 + i); h.position.set(x, 0, z); h.rotation.y = ry; v.add(h); });
  scatterTrees(v, 4, 77, (q) => [(q() - 0.5) * 3, (q() - 0.5) * 3], 0.6);
  const tg = new THREE.Group(); g.add(tg); scatterTrees(tg, 30, 88, (q) => { const x = (q() - 0.5) * 44, z = (q() - 0.5) * 44; return Math.abs(x % P) < 0.25 || Math.abs(z % P) < 0.25 ? [x, z] : null; }, 1.0);
  const glow = new THREE.PointLight("#FF8A3D", 0, 40, 1.2); glow.position.set(0, 4, 0); g.add(glow);
  return { ...s, burns, glow };
};
const shotC1 = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:C1", buildC1), t = (f - 221) / 100, a = (38 - 14 * ease.io(t)) * Math.PI / 180, R = 27 - 3 * ease.io(t);
  place(S.cam, look([Math.sin(a) * R, 17 - 2 * t, Math.cos(a) * R], [0, 0, -1], 34), env);
  const grey = ease.io(ramp(f, 262, 302));
  applyMood(S, mixMood(BURN, SMOG, grey), [-0.5, 0.55, -0.6], [0, 0, 0]);
  let lit = 0;
  S.burns.forEach((b, k) => { const on = ease.out(ramp(f, b.t0, b.t0 + 14)); lit += on; b.fires.forEach((fr, q) => poseFire(fr, f + k * 9 + q * 4, on * (1 - grey * 0.35)));
    poseSmoke(b.sm, f + k * 17, new THREE.Vector3(b.x, 0.4, b.z), on, 6 + grey * 2, 0.55 + grey * 0.2, 0.45, 2.6); });
  S.glow.intensity = lit * 8 * (1 - grey * 0.6);
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {});
};

// ================================================================ C2 · and we coughed our way through Diwali (321-401)
const buildC2 = () => {
  const s = set(8, LANE.fog, 3, 24), g = s.scene, r = rand(41);
  g.add(groundPlane(200, "#AE9A76"));
  const lane = mesh(rboxGeo(1.7, 0.04, 60, 0.02), mat("#C4AF88", { rough: 1 }), false); lane.position.set(0, 0.0, -25); lane.receiveShadow = true; g.add(lane);
  const diyas: { d: THREE.Group; k: number }[] = [];
  for (let i = 0; i < 7; i++) [-1, 1].forEach((side) => {
    const h = house(2.6, 2.3 + r() * 0.6, 2.2, 60 + i * 2 + (side > 0 ? 1 : 0)), z = 0.2 - i * 3.0; h.position.set(side * 2.05, 0, z); h.rotation.y = -side * Math.PI / 2; g.add(h);
    if (i < 3) [-0.55, 0.55].forEach((dz) => { const dy = diya(); dy.position.set(side * 0.78, 0.1, z + dz + 0.3); g.add(dy); diyas.push({ d: dy, k: i }); });
  });
  const haze = smoke(14, "#A79E92", 91); (haze.mesh.material as THREE.MeshStandardMaterial).opacity = 0.45; g.add(haze.mesh);
  const k = kid(); k.root.position.set(-0.25, 0, 1.6); g.add(k.root);
  return { ...s, diyas, k, haze };
};
const COUGH = [336, 346, 356];
const shotC2 = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:C2", buildC2), t = ease.io((f - 321) / 80);
  place(S.cam, look(lerpV([0.55, 1.15, 5.6], [0.45, 1.1, 5.0], t), [-0.1, 0.75, -2.5], 38), env);
  applyMood(S, LANE, [0.4, 0.6, -0.7], [0, 0, -2]);
  S.diyas.forEach(({ d, k }, i) => { const on = ease.out(ramp(f, 352 + k * 7 + (i % 2), 358 + k * 7 + (i % 2))), fl = 1 + 0.12 * Math.sin(f * 0.9 + i * 1.7);
    d.userData.fl.visible = on > 0.01; d.userData.fl.scale.setScalar(Math.max(0.01, on * fl)); d.userData.halo.visible = on > 0.01; d.userData.halo.scale.setScalar(Math.max(0.01, on * fl * 1.4)); d.userData.pl.intensity = on * 2.2 * fl; });
  poseSmoke(S.haze, f * 0.4, new THREE.Vector3(-1.5, 1.4, -6), 0.6, 1.5, 0.7, 2.0, 4);
  const c = pulse(f, COUGH, 9), hand = ease.io(ramp(f, 328, 336)) * (1 - ease.io(ramp(f, 372, 384)));
  posePerson(S.k, { armR: [lerp(0.1, 2.25, hand), lerp(0.12, -0.32, hand)], armL: [0.1 + c * 0.2, 0.15], lean: c * 0.22, nod: c * 0.25, blink: c > 0.25 || blinkAt(f, 60), headTurn: lerp(0.25, -0.2, ease.io(ramp(f, 360, 380))), mouth: c * 0.6 });
  S.k.root.rotation.y = -0.25;
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {});
};

// ================================================================ D · I asked him once why he burnt it ... "who's going to buy straw?" (401-583)
const SEAT = 0.24;
const buildD = () => {
  const s = set(5, EVE.fog, 9, 48), g = s.scene;
  g.add(groundPlane(200, "#B3A06F"));
  const yard = mesh(new THREE.CircleGeometry(4.5, 48), mat("#C9B486", { rough: 1 }), false); yard.rotation.x = -Math.PI / 2; yard.position.y = 0.005; yard.receiveShadow = true; g.add(yard);
  const h = house(5.2, 2.6, 2.4, 71); h.position.set(-0.6, 0, -3.4); g.add(h);
  const tr = tree(5, 1.55); tr.position.set(2.3, 0, -1.5); g.add(tr);
  const cp = charpai(2.0, 0.9, SEAT); g.add(cp);
  const k = kid(); k.root.position.set(-0.5, seatY(k, SEAT + 0.04), 0.05); k.root.rotation.y = 0.35; g.add(k.root);
  const d = dadaji(); d.root.position.set(0.45, seatY(d, SEAT + 0.04), 0.0); d.root.rotation.y = -0.28; g.add(d.root);
  [[-6, -9], [6, -12], [-3, -16]].forEach(([x, z], i) => { const t2 = tree(80 + i, 1.6); t2.position.set(x, 0, z); g.add(t2); });
  return { ...s, k, d };
};
const shotD = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:D", buildD), t = ease.io((f - 401) / 182);
  place(S.cam, look(lerpV([0.1, 1.35, 6.9], [0.2, 1.3, 6.1], t), [0.0, 0.95, 0], 32), env);
  applyMood(S, EVE, [0.6, 0.55, 0.55], [0, 0, 0]);
  const shrug = ease.out(ramp(f, 528, 540)) * (1 - ease.io(ramp(f, 566, 580)));
  posePerson(S.k, { sit: 1, armL: [0.55, 0.05], armR: [0.55, 0.05], mouth: talk(f, 405, 470), blink: blinkAt(f, 60, 7), headTurn: 0.35, headTilt: 0.08 + 0.05 * Math.sin(f * 0.05) });
  posePerson(S.d, { sit: 1, bob: shrug * 0.035, armL: [0.5 + shrug * 0.25, 0.1 + shrug * 0.38], armR: [0.5 + shrug * 0.25, 0.1 + shrug * 0.38], mouth: talk(f, 482, 520) + talk(f, 524, 562), blink: blinkAt(f, 75, 3),
    headTurn: lerp(-0.45, -0.15, ease.io(ramp(f, 478, 495))), headTilt: shrug * 0.16, nod: -shrug * 0.06 });
  draw3d(ctx, env, S.scene, S.cam, GL);
  // his answer as a speech bubble: a bale, a rupee, a question
  const [hx, hy] = screenPx(S.cam, new THREE.Vector3(0.55, 1.62, 0), env);
  over(ctx, env, () => {
    const b = ease.back(ramp(f, 520, 532)) * (1 - ramp(f, 576, 583));
    if (b > 0) { const bx = clamp(hx + 120, 300, 780), by = hy - 230; ctx.save(); ctx.translate(bx, by); ctx.scale(b, b);
      ctx.shadowColor = "rgba(7,40,25,0.25)"; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10; rr(ctx, -230, -110, 460, 220, 60); fill(ctx, K.paper); ctx.shadowColor = "transparent";
      poly(ctx, [[-110, 100], [-30, 100], [hx - bx - 10, hy - by - 30]]); fill(ctx, K.paper);
      bale2d(ctx, env, -120, 40, 0.85, -0.08, 9);
      ctx.fillStyle = K.forest; ctx.font = "900 120px Archivo"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("₹?", 90, 6); ctx.restore(); }
  });
};

// ================================================================ E · Last October, I baled ours instead (583-665)
const EJECT = [602, 620, 638, 656], HITCH = 2.4;
const tx = (f: number) => -4.2 + 0.105 * (f - 583) + 0.3 * ease.out(ramp(f, 583, 600));
const buildE = () => {
  const s = set(9, DAY.fog, 22, 95), g = s.scene, r = rand(51);
  g.add(groundPlane(400, "#CDB06A"));
  g.add(stubbleField(5200, () => ({ x: -16 + r() * 34, z: -10 + r() * 16 }), 9));
  const segs: THREE.Mesh[] = []; for (let x = -16; x < 18; x += 0.9) { const w = windrow(0.7, 40 + Math.round(x)); w.position.set(x, 0, 0); g.add(w); segs.push(w); }
  const tr = tractor(); g.add(tr); const bl = baler(); g.add(bl);
  const gs = grandson(), seat = tr.userData.seatAt as THREE.Group; gs.root.position.set(seat.position.x - 0.05, seatY(gs, seat.position.y + 0.02), 0); gs.root.rotation.y = Math.PI / 2; tr.add(gs.root);
  const bales = EJECT.map((_, i) => { const b = bale(60 + i); g.add(b); return b; });
  const ex = smoke(14, "#8F8B86", 13); g.add(ex.mesh);
  [[-30, -60, 30, 8, "#8DB487"], [20, -70, 34, 10, "#7EA57E"]].forEach(([x, z, rr, h, c], i) => { const m = hill(rr as number, h as number, c as string, 30 + i); m.position.set(x as number, -0.2, z as number); g.add(m); });
  const tg = new THREE.Group(); g.add(tg); scatterTrees(tg, 14, 99, (q) => [-20 + q() * 50, -16 - q() * 12], 1.4);
  const clouds = [cloud(7, 2.4), cloud(8, 1.8)]; clouds.forEach((c, i) => { c.position.set(-6 + i * 18, 15 + i * 2, -60); g.add(c); });
  return { ...s, segs, tr, bl, gs, bales, ex };
};
const shotE = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:E", buildE), x = tx(f), bx = x - HITCH, pick = bx + 0.95;
  place(S.cam, look([x + 3.6, 2.1, 7.2], [x - 1.9, 0.85, 0], 38), env);
  applyMood(S, DAY, [-0.35, 0.7, 0.55], [x - 1, 0, 0]);
  S.tr.position.set(x, 0, 0); S.tr.rotation.z = Math.sin(f * 0.9) * 0.004; spinWheels(S.tr, x);
  S.bl.position.set(bx, 0, 0); spinWheels(S.bl, x);
  S.segs.forEach((w) => (w.visible = w.position.x - 0.35 > pick - 0.1));
  S.bales.forEach((b, i) => { const at = EJECT[i]; b.visible = f >= at; const xe = tx(at) - HITCH - 1.05, u = ramp(f, at, at + 10);
    b.position.set(xe - u * 0.35, Math.max(0, 0.42 * (1 - u) + Math.sin(u * Math.PI) * 0.18), 0); b.rotation.set(0, 0, (1 - u) * 0.5); });
  posePerson(S.gs, { sit: 1, armL: [1.15, 0.12], armR: [1.15, -0.02], headTurn: -0.75 * ease.io(ramp(f, 612, 624)) * (1 - ease.io(ramp(f, 640, 652))), mouth: 0, blink: blinkAt(f, 70, 4) });
  poseSmoke(S.ex, f, new THREE.Vector3(x + 0.85, 1.95, 0.2), 0.7, 1.6, 0.16, -1.2, 0.1);
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {});
};

// ================================================================ F · A pellet plant two hours away bought all of it (665-767)
const SF = 0.55; // the set's prop scale: a tabletop
const ROAD: V3[] = [[0.9, 0, 3.2], [0.2, 0, 1.6], [-0.7, 0, 0.4], [0.6, 0, -1.2], [0.1, 0, -2.6], [0.55, 0, -3.35]];
const buildF = () => {
  const s = set(9, DAY.fog, 30, 120), g = s.scene, r = rand(61);
  g.add(groundPlane(400, "#7FB563"));
  const tile = mesh(cylGeo(9, 9, 0.02, 64), mat("#8CC06E", { rough: 0.95 }), false); tile.position.y = 0.0; tile.receiveShadow = true; g.add(tile);
  const farm = mesh(rboxGeo(3.6, 0.06, 2.6, 0.03), mat("#D3B66E", { rough: 1 }), false); farm.position.set(-1.1, 0.03, 3.6); farm.receiveShadow = true; g.add(farm);
  const st = stubbleField(900, () => ({ x: -2.8 + r() * 3.4, z: 2.4 + r() * 2.4 }), 3); st.position.y = 0.05; st.scale.set(1, 0.7, 1); g.add(st);
  const curve = new THREE.CatmullRomCurve3(ROAD.map((p) => new THREE.Vector3(...p)), false, "centripetal");
  const pts = curve.getSpacedPoints(80), pos: number[] = [], idx: number[] = [], W2 = 0.42;
  pts.forEach((p, i) => { const tg = curve.getTangentAt(i / 80), n = new THREE.Vector3(-tg.z, 0, tg.x).normalize(); pos.push(p.x + n.x * W2, 0.03, p.z + n.z * W2, p.x - n.x * W2, 0.03, p.z - n.z * W2); if (i) { const a = (i - 1) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
  const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); rg.setIndex(idx); rg.computeVertexNormals();
  const road = new THREE.Mesh(rg, mat("#E4CF9E", { rough: 1 })); road.receiveShadow = true; if (road.geometry.attributes.normal.getY(0) < 0) (road.material as THREE.Material).side = THREE.DoubleSide; (road.material as THREE.Material).side = THREE.DoubleSide; g.add(road);
  const pl = plant(); pl.scale.setScalar(0.62); pl.position.set(0.0, 0, -3.9); pl.rotation.y = -0.25; g.add(pl);
  const heap = pelletHeap(320, 5); g.add(heap);
  const house1 = house(1.4, 1.1, 1.1, 90); house1.position.set(-2.6, 0, 1.9); house1.rotation.y = 0.5; g.add(house1);
  const tg = new THREE.Group(); g.add(tg); scatterTrees(tg, 26, 123, (q) => { const a = q() * TAU, d = 3 + q() * 6; const x = Math.cos(a) * d, z = Math.sin(a) * d; return Math.abs(x - 0.2) < 1.6 && z > -5 && z < 4.6 ? null : [x, z]; }, 0.55);
  const stack: THREE.Group[] = [[-0.5, 0, 0], [0.0, 0, 0], [0.5, 0, 0], [-0.25, 0.28, 0], [0.25, 0.28, 0]].map(([x, y], i) => { const b = bale(80 + i); b.scale.setScalar(SF); b.position.set(-0.9 + x, y, 3.3); g.add(b); return b; });
  const tk = truck(); tk.scale.setScalar(SF); g.add(tk);
  const sm = smoke(16, "#EEF2EE", 17); g.add(sm.mesh);
  return { ...s, curve, pl, heap, stack, tk, sm };
};
const shotF = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:F", buildF), t = ease.io((f - 665) / 102), a = (-8 + 14 * t) * Math.PI / 180;
  place(S.cam, look([Math.sin(a) * 15.5, 12.5 - t * 0.8, Math.cos(a) * 15.5], [0.0, 0, -0.1], 36), env);
  applyMood(S, DAY, [-0.5, 0.75, 0.35], [0, 0, 0]);
  // the truck waits at the farm, is loaded, then drives the road to the plant
  const go = ease.io(ramp(f, 722, 758)), u = go * 0.999, p = S.curve.getPointAt(u), tg = S.curve.getTangentAt(Math.min(0.999, u + 0.001));
  S.tk.position.copy(p); S.tk.rotation.y = Math.atan2(-tg.z, tg.x); spinWheels(S.tk, go * S.curve.getLength() / SF);
  S.scene.updateMatrixWorld(true);
  const load = (S.tk.userData.load as THREE.Group).children;
  S.stack.forEach((b, i) => { const t0 = 698 + i * 3.2, v = ease.io(ramp(f, t0, t0 + 8)); const landed = v >= 1;
    load[i].visible = landed; b.visible = !landed;
    if (!landed) { const home = new THREE.Vector3([-1.4, -0.9, -0.4, -1.15, -0.65][i], [0, 0, 0, 0.28, 0.28][i], 3.3), dst = load[i].getWorldPosition(new THREE.Vector3()); b.position.lerpVectors(home, dst, v); b.position.y += Math.sin(v * Math.PI) * 0.6; b.rotation.y = v * S.tk.rotation.y; } });
  const work = ramp(f, 745, 752); const g1 = S.pl.userData.g1 as THREE.Mesh, g2 = S.pl.userData.g2 as THREE.Mesh; g1.rotation.z = (f - 665) * (0.03 + work * 0.0) + work * (f - 745) * 0.09; g2.rotation.z = -g1.rotation.z * 1.6;
  const chute = S.pl.localToWorld((S.pl.userData.chuteEnd as THREE.Vector3).clone()), top = S.pl.localToWorld((S.pl.userData.chimneyTop as THREE.Vector3).clone());
  S.heap.position.set(chute.x + 0.15, 0, chute.z + 0.1); poseHeap(S.heap, ease.out(ramp(f, 746, 767)), 0.55);
  poseSmoke(S.sm, f, top, 0.35 + 0.65 * work, 2.6, 0.28, 0.6, 0.15);
  draw3d(ctx, env, S.scene, S.cam, GL);
  const [rx, ry] = screenPx(S.cam, S.curve.getPointAt(0.5), env), [sx, sy] = screenPx(S.cam, new THREE.Vector3(-0.9, 0.6, 3.3), env);
  over(ctx, env, () => {
    const pill = ease.back(ramp(f, 690, 700)) * (1 - ramp(f, 728, 736)); if (pill > 0) { ctx.save(); ctx.translate(clamp(rx - 210, 200, 880), ry - 40); ctx.scale(pill, pill); rr(ctx, -150, -46, 300, 92, 46); fill(ctx, K.forest); circ(ctx, -92, 0, 26); fill(ctx, K.paper); ctx.fillStyle = K.forest; ctx.fillRect(-94, -18, 5, 20); ctx.fillRect(-94, -2, 18, 5); ctx.fillStyle = K.paper; ctx.font = "800 44px Archivo"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillText("2 HRS", -54, 3); ctx.restore(); }
    const st = ease.back(ramp(f, 718, 728)); if (st > 0) { ctx.save(); ctx.translate(clamp(sx - 40, 220, 860), sy - 150); ctx.rotate(-0.16); ctx.scale(st, st); rr(ctx, -170, -58, 340, 116, 18); fill(ctx, K.harvest); rr(ctx, -156, -44, 312, 88, 12); fill(ctx, K.harvestD); rr(ctx, -148, -36, 296, 72, 10); fill(ctx, K.harvest); ctx.fillStyle = K.forest; ctx.font = "900 58px Archivo"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("ALL SOLD", 0, 4); ctx.restore(); }
  });
};

// ================================================================ G · Dadaji watched the truck leave. He didn't say much. (767-863)
const buildG = () => {
  const s = set(6, SUNSET.fog, 12, 120), g = s.scene, r = rand(71);
  g.add(groundPlane(600, "#B9A46B"));
  const road = mesh(rboxGeo(2.4, 0.04, 300, 0.02), mat("#DCC392", { rough: 1 }), false); road.position.set(0.95, 0.0, -148); road.receiveShadow = true; g.add(road);
  g.add(stubbleField(5200, () => { const x = -9 + r() * 20, z = -30 + r() * 33; return Math.abs(x - 0.95) < 1.4 ? null : { x, z }; }, 11, "#B08A3E"));
  for (let i = 0; i < 14; i++) { const t = tree(130 + i, 1.2 + (i % 3) * 0.2); t.position.set(i % 2 ? 3.6 + (i % 3) : -2.8 - (i % 4), 0, -8 - i * 7); g.add(t); }
  [[-40, -120, 40, 9, "#B08A79"], [40, -140, 50, 12, "#A88676"]].forEach(([x, z, rr, h, c], i) => { const m = hill(rr as number, h as number, c as string, 70 + i); m.position.set(x as number, -0.2, z as number); g.add(m); });
  const p = pillar(); p.position.set(-1.55, 0, -0.3); g.add(p);
  const wall = mesh(rboxGeo(3, 1.2, 0.4, 0.05), mat("#C77A52", { rough: 0.95 })); wall.position.set(-3.6, 0.6, -0.3); g.add(wall);
  const sun = sunDisc("#FFD38C", 7); g.add(sun);
  const tk = truck(); tk.rotation.y = Math.PI / 2; g.add(tk);
  const d = dadaji(); d.root.position.set(-0.55, 0, 0.35); d.root.rotation.y = Math.PI + 0.12; g.add(d.root);
  const dust = smoke(20, "#D8C094", 5); (dust.mesh.material as THREE.MeshStandardMaterial).opacity = 0.6; g.add(dust.mesh);
  return { ...s, tk, d, sun, dust };
};
const shotG = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:G", buildG), t = ease.io((f - 767) / 96);
  place(S.cam, look(lerpV([-0.2, 1.55, 4.0], [-0.25, 1.52, 3.4], t), [0.5, 1.15, -12], 38), env);
  S.sun.position.set(S.cam.position.x + 14, 10, S.cam.position.z - 170); S.sun.lookAt(S.cam.position);
  applyMood(S, SUNSET, [0.3, 0.3, -0.9], [0, 0, -2]);
  const u = ease.in(ramp(f, 770, 862)), z = lerp(-3.5, -75, u);
  S.tk.position.set(0.95, 0, z); spinWheels(S.tk, -z);
  poseSmoke(S.dust, f, new THREE.Vector3(0.95, 0.2, z + 2.2), 0.6 * (1 - u * 0.5), 1.4, 0.4, 0, 1.6);
  const down = ease.io(ramp(f, 826, 846));
  posePerson(S.d, { armR: [0.25, 0.75], armL: [0.05, 0.12], nod: down * 0.22, headTilt: -down * 0.06, lean: down * 0.04 });
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {});
};

// ================================================================ H1 · He wasn't wrong, you know. (863-908)
const buildH = () => {
  const s = set(3, SUNSET.fog, 6, 80), g = s.scene;
  g.add(groundPlane(400, "#B9A46B"));
  const tg = new THREE.Group(); g.add(tg); scatterTrees(tg, 10, 151, (q) => [-14 + q() * 28, -10 - q() * 14], 1.3);
  const sun = sunDisc("#FFD38C", 6); g.add(sun);
  const rim = new THREE.DirectionalLight("#FFA65A", 2.2); rim.position.set(3, 3, -4); g.add(rim, rim.target);
  const d = dadaji(); g.add(d.root);
  return { ...s, d, sun };
};
const shotH1 = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:H", buildH), t = ease.io((f - 863) / 45);
  place(S.cam, look(lerpV([0.4, 1.3, 2.75], [0.34, 1.3, 2.45], t), [0.0, 1.24, 0], 30), env);
  S.sun.position.set(-20, 6, -90); S.sun.lookAt(S.cam.position);
  applyMood(S, { ...SUNSET, near: 6, far: 60, sun: "#FFE2BE", sunI: 2.6 }, [-0.5, 0.35, 0.8], [0, 1.2, 0]);
  posePerson(S.d, { blink: f > 884 && f < 890, headTilt: 0.04, nod: 0.05 * Math.sin((f - 863) * 0.12), mouth: 0, armL: [0.05, 0.12], armR: [0.05, 0.12] });
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {});
};

// ================================================================ map · no one to sell it to ... IndiaBiomass is changing that (908-1182)
type P2 = [number, number];
const MS = 1 / 125, mp = ([x, y]: P2): [number, number] => [(x - 540) * MS, (y - 1000) * MS];
const FARMS: P2[] = [[300, 760], [470, 690], [640, 780], [780, 900], [380, 950], [560, 1000], [720, 1080], [300, 1140], [470, 1210], [640, 1260], [820, 1210], [420, 1380]];
const FACT: P2[] = [[150, 620], [930, 760], [140, 1290], [930, 1340], [620, 560]];
const LAND: P2[] = [[220, 600], [520, 520], [760, 600], [900, 760], [940, 1000], [920, 1240], [800, 1420], [560, 1480], [320, 1420], [190, 1220], [170, 960], [180, 760]];
const nearest = (p: P2) => FACT.reduce((a, q, i) => (Math.hypot(q[0] - p[0], q[1] - p[1]) < Math.hypot(FACT[a][0] - p[0], FACT[a][1] - p[1]) ? i : a), 0);
const LTOP = 0.36;
const buildMap = () => {
  const s = set(6, "#F7F6F2", 60, 200), g = s.scene;
  const plate = mesh(rboxGeo(9.5, 0.3, 11.5, 0.12), mat(C3.paper, { rough: 0.9 }), false); plate.position.y = -0.15; plate.receiveShadow = true; g.add(plate);
  for (let i = -5; i <= 5; i++) { const a = mesh(rboxGeo(0.025, 0.004, 11.2, 0.001), mat("#E2DDD0"), false); a.position.set(i * 0.85, 0.002, 0); g.add(a); }
  for (let i = -6; i <= 6; i++) { const a = mesh(rboxGeo(9.2, 0.004, 0.025, 0.001), mat("#E2DDD0"), false); a.position.set(0, 0.002, i * 0.85); g.add(a); }
  const lc = new THREE.CatmullRomCurve3(LAND.map((p) => { const [x, z] = mp(p); return new THREE.Vector3(x, -z, 0); }), true, "centripetal");
  const sh = new THREE.Shape(lc.getPoints(140).map((v) => new THREE.Vector2(v.x, v.y)));
  const lg = new THREE.ExtrudeGeometry(sh, { depth: LTOP - 0.06, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 3, curveSegments: 4 }); lg.rotateX(-Math.PI / 2);
  const land = new THREE.Mesh(lg, mat("#A8D49B", { rough: 0.9 })); land.castShadow = true; land.receiveShadow = true; g.add(land);
  const inside = (x: number, z: number) => { const pts = lc.getPoints(80); let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const a = pts[i], b = pts[j]; if (((a.y > -z) !== (b.y > -z)) && x < ((b.x - a.x) * (-z - a.y)) / (b.y - a.y) + a.x) c = !c; } return c; };
  const tg = new THREE.Group(); tg.position.y = LTOP; g.add(tg); scatterTrees(tg, 60, 171, (q) => { const x = (q() - 0.5) * 7, z = (q() - 0.5) * 8; if (!inside(x * 1.12, z * 1.12)) return null; return FARMS.some((p) => { const [fx, fz] = mp(p); return Math.hypot(fx - x, fz - z) < 0.55; }) ? null : [x, z]; }, 0.16);
  const farms = FARMS.map((p, i) => { const [x, z] = mp(p), pin = farmPin(200 + i); pin.position.set(x, LTOP, z); g.add(pin);
    const ringM = new THREE.MeshBasicMaterial({ color: C3.harvestD, transparent: true, opacity: 0.5, depthWrite: false }); const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.025, 6, 48), ringM); ring.rotation.x = -Math.PI / 2; ring.position.set(x, LTOP + 0.02, z); g.add(ring);
    const q = FACT[nearest(p)], [qx, qz] = mp(q), len = Math.hypot(qx - x, qz - z), link = mesh(cylGeo(0.035, 0.035, 1, 10), mat(C3.forest2, { rough: 0.6 }), false);
    link.geometry = link.geometry.clone(); link.geometry.translate(0, 0.5, 0); link.geometry.rotateX(Math.PI / 2); link.position.set(x, LTOP + 0.16, z); link.lookAt(qx, LTOP + 0.16, qz); g.add(link);
    const pod = mesh(sphGeo(0.06, 12, 10), mat(C3.harvest, { rough: 0.5 })); g.add(pod);
    return { pin, ring, ringM, link, len, pod, a: [x, z] as [number, number], b: [qx, qz] as [number, number] }; });
  const facts = FACT.map(([x, y]) => { const [wx, wz] = mp([x, y]), p = factoryPin(); p.position.set(wx, LTOP, wz); p.scale.setScalar(1.1); g.add(p); return p; });
  const fsm = facts.map((_, i) => { const sm = smoke(10, "#DCE6DF", 500 + i); g.add(sm.mesh); return sm; });
  // factories off the island stand on the plate
  facts.forEach((p) => { const [x, z] = [p.position.x, p.position.z]; if (!inside(x, z)) p.position.y = 0; });
  return { ...s, farms, facts, fsm };
};
const shotMap = (ctx: Ctx, f: number, env: Env) => {
  const S = memo(env, "d3:map", buildMap), t = ease.io((f - 908) / 274), a = (-6 + 10 * t) * Math.PI / 180, R = 12.8 - 1.4 * t;
  place(S.cam, look([Math.sin(a) * R, 12.2 - 0.8 * t, Math.cos(a) * R], [0, 0, -0.85], 36), env);
  applyMood(S, { ...DAY, top: "#EEF1EA", hz: "#F7F6F2", fog: "#F7F6F2", near: 60, far: 200, sunI: 2.3, skyI: 1.25 }, [-0.45, 0.8, 0.4], [0, 0, 0]);
  const conn = f >= 1011, lonely = !conn ? ramp(f, 960, 995) : 0;
  S.farms.forEach((fm, i) => {
    const pop = ease.back(ramp(f, 910 + i * 3, 922 + i * 3)); fm.pin.scale.setScalar(Math.max(0.001, pop)); fm.pin.position.y = LTOP;
    const per = 40, u = ((f + i * 7) % per) / per; fm.ring.visible = !conn && pop > 0.9; fm.ring.scale.setScalar(0.42 + u * 0.75); fm.ringM.opacity = (1 - u) * 0.6 * (1 - lonely * 0.7);
    (fm.pin.userData.disc as THREE.Mesh).material = mat(conn ? col("#D9CFB6", C3.harvest, ramp(f, 1090, 1112)) : col(C3.harvest, "#D9CFB6", lonely), { rough: 0.6 });
    const gl = conn ? ease.io(ramp(f, 1077 + i * 2, 1105 + i * 2)) : 0; fm.link.visible = gl > 0.001; fm.link.scale.set(1, 1, Math.max(0.001, gl * fm.len));
    const pu = ((f * 1.2 + i * 13) % 40) / 40; fm.pod.visible = gl >= 1; fm.pod.position.set(lerp(fm.a[0], fm.b[0], pu), LTOP + 0.16, lerp(fm.a[1], fm.b[1], pu));
  });
  S.facts.forEach((p, i) => { const pop = conn ? ease.back(ramp(f, 1024 + i * 7, 1036 + i * 7)) : 0; p.visible = pop > 0.001; p.scale.setScalar(Math.max(0.001, pop * 1.1));
    const top = p.localToWorld((p.userData.top as THREE.Vector3).clone()); poseSmoke(S.fsm[i], f + i * 9, top, pop > 0.9 ? ramp(f, 1124, 1134) : 0, 0.9, 0.12, 0.3, 0.05); });
  draw3d(ctx, env, S.scene, S.cam, GL);
  over(ctx, env, () => {
    if (conn) { const v = ease.out(ramp(f, 1013, 1025)); ctx.save(); ctx.globalAlpha = v; ctx.translate(0, (1 - v) * 20); ctx.fillStyle = K.forest; ctx.font = "900 84px Archivo"; ctx.textAlign = "center"; ctx.fillText("IndiaBiomass", 540, 250); ctx.fillStyle = K.harvestD; ctx.font = "700 34px Archivo"; ctx.fillText("FARMS  ·  FACTORIES  ·  ONE MARKET", 540, 308); ctx.restore(); }
    else { const v = ease.out(ramp(f, 966, 978)); if (v > 0) { ctx.save(); ctx.globalAlpha = v; ctx.fillStyle = K.forest; ctx.font = "900 76px Archivo"; ctx.textAlign = "center"; ctx.fillText("NO BUYER.", 540, 250); ctx.fillText("NO MARKET.", 540, 340); ctx.restore(); } }
  });
};

// ---------------------------------------------------------------- assembly
const GL = { shadows: true, toneMapping: THREE.NeutralToneMapping, exposure: 1.0, clear: "#000000", ss: 2 } as const;
let _f = 0;
const over = (ctx: Ctx, env: Env, paint: () => void) => {
  ctx.save(); ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0); paint(); ctx.restore();
  vignette(ctx, env, 0.22, "#2a1a0c"); grain(ctx, env, _f, 0.022);
};
const SHOTS: [string, number, number, (c: Ctx, f: number, env: Env) => void][] = [
  ["A", 0, 84, shotA], ["B", 84, 221, shotB], ["C1", 221, 321, shotC1], ["C2", 321, 401, shotC2], ["D", 401, 583, shotD],
  ["E", 583, 665, shotE], ["F", 665, 767, shotF], ["G", 767, 863, shotG], ["H1", 863, 908, shotH1], ["map", 908, FIN, shotMap],
];
// cuts land on the voice's phrases, so the film is one shot that picks its set by frame
const draw = (ctx: Ctx, f: number, env: Env) => {
  _f = f; const sc = SHOTS.find(([, a, b]) => f >= a && f < b) ?? SHOTS[SHOTS.length - 1]; sc[3](ctx, f, env);
  ctx.save(); ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0); caption(ctx, f, CUES, 1500); ctx.restore();
};
const shots: Shot[] = [{ id: "reel", start: 0, end: FIN, draw }];

export const dadaji3d: Film = {
  meta: { title: "Dadaji vs me · IndiaBiomass · 3D", W: 1080, H: 1920, fps: 30, bpm: 90, durationFrames: FIN, kind: "story",
    checks: { none: { "3d": "toy-diorama sets rebuilt per frame from the frame number; characters are posed directly, nothing is carried by a rig the 3D checks register" } } },
  assets: { images: {} },
  shots,
};
