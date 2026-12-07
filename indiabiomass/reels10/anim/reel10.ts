import { rng, type Ctx, type Env, type P } from "./core";
import type { Film, Shot } from "./film";
import { clamp, lerp, mix, smooth } from "./gallery";
import data from "./dadajiData.json";
import {
  K, MOOD, blendMood, sky, sun, clouds, ridge, fieldRows, stubble, paddyTuft, flame, smokeColumn, bale, tractor, baler, plant, pelletHeap, pellet, PELLET,
  house, truckRear, truckSide, tree, dadaji, kid, grandson, charpai, caption, ease, ramp, poly, spoly, rr, circ, ell, fill, longShadow, grain, ribbon, type Cue, type Mood,
} from "./ibKit";

// DADAJI VS ME · IndiaBiomass reel, flat vector. A grandson tells how his grandfather burnt paddy straw for forty
// years because nobody would buy it, and how he sold this year's straw instead. One token returns: the bale.
const CUES = (data as { cues: Cue[] }).cues;
const FIN = 1182;
const push = (c: Ctx, t: number, amt = 0.05, cx = 540, cy = 960) => { const k = 1 + amt * t; c.translate(cx, cy); c.scale(k, k); c.translate(-cx, -cy); };
const CL: [number, number, number][] = [[140, 520, 0.9], [640, 380, 0.7], [980, 600, 0.6], [420, 700, 0.5]];

const landscape = (c: Ctx, env: Env, f: number, m: Mood, hz: number, ground: string, cloudCol = K.paper) => {
  sky(c, m, hz); sun(c, m, 820, 360, 70, f); clouds(c, f, cloudCol, CL);
  ridge(c, [[-50, hz - 40], [160, hz - 110], [380, hz - 60], [600, hz - 130], [820, hz - 70], [1130, hz - 120]], hz + 10, m.far);
  ridge(c, [[-50, hz - 10], [250, hz - 60], [520, hz - 20], [760, hz - 50], [1130, hz - 10]], hz + 10, m.mid);
  c.fillStyle = ground; c.fillRect(-60, hz, 1200, 1000);
};
const windrow = (c: Ctx, env: Env, x0: number, x1: number, y: number, h: number, seed: number) => {
  const r = rng(seed), top: P[] = []; for (let x = x0; x <= x1; x += 40) top.push([x, y - h * (0.7 + r() * 0.3)]);
  poly(c, [[x0 - 20, y], ...smooth(top, false, 6), [x1 + 20, y]]); fill(c, K.straw);
  poly(c, [[x0 - 20, y], ...smooth(top, false, 6), [x1 + 20, y]]); grain(c, env, 0.5, x0, y - h, x0, y);
  rr(c, x0 - 20, y - h * 0.28, x1 - x0 + 40, h * 0.28, h * 0.14); fill(c, K.strawD);
};

// ---------------------------------------------------------------- A · My dadaji grew paddy for forty years (0-84)
const shotA = (c: Ctx, f: number, env: Env) => {
  const t = f / 84; c.save(); push(c, ease.io(t), 0.06, 540, 900);
  const ripe = ease.io(ramp(f, 50, 82)); // forty seasons pass: green to gold
  landscape(c, env, f, MOOD.day, 980, mix(K.paddy, K.stubble, ripe));
  fieldRows(c, 980, 1950, mix(K.paddy, K.stubble, ripe), mix(K.paddyD, K.stubbleD, ripe), 10);
  for (let row = 0; row < 4; row++) { const y = 1040 + row * 70, s = 0.4 + row * 0.15; for (let i = 0; i < 12; i++) paddyTuft(c, i * 100 + (row % 2) * 50, y, s, f, mix(K.paddyL, K.strawL, ripe), mix(K.paddyD, K.strawD, ripe), i + row); }
  dadaji(c, env, 540, 1460, 1.25, { f, blink: f % 70 > 64, armL: 0.18, armR: 0.18 + Math.sin(f * 0.05) * 0.02 });
  for (let row = 0; row < 3; row++) { const y = 1480 + row * 150, s = 1.2 + row * 0.5; for (let i = 0; i < 7; i++) paddyTuft(c, i * 170 + (row % 2) * 85, y, s, f, mix(K.paddyL, K.strawL, ripe), mix(K.paddyD, K.strawD, ripe), i * 2 + row); }
  c.restore();
  // year counter: forty seasons in a second
  const yr = Math.max(1, Math.round(lerp(1, 40, ease.io(ramp(f, 48, 80))))), vis = ease.back(ramp(f, 44, 52));
  if (vis > 0) { c.save(); c.translate(540, 300); c.scale(vis, vis); rr(c, -170, -62, 340, 124, 62); fill(c, K.forest); c.fillStyle = K.harvest; c.font = "800 26px Archivo"; c.textAlign = "center"; c.fillText("HARVEST", 0, -14); c.fillStyle = K.paper; c.font = "900 50px Archivo"; c.fillText(`NO. ${yr}`, 0, 38); c.restore(); }
};

// ---------------------------------------------------------------- B · every year after harvest, he set the straw on fire (84-221)
const ROWS: [number, number, number, number][] = [[1180, 30, 0.5, 30], [1300, 46, 0.72, 31], [1440, 66, 1, 32]];
const fireFront = (f: number, row: number) => lerp(360, 1180, ease.io(ramp(f, 165 + row * 9, 221)));
const shotB = (c: Ctx, f: number, env: Env) => {
  const t = (f - 84) / 137; c.save(); push(c, ease.io(t), 0.05, 400, 1300);
  const burn = ramp(f, 165, 221), m = blendMood(MOOD.dusk, MOOD.eve, burn);
  landscape(c, env, f, m, 1000, K.stubble);
  fieldRows(c, 1000, 1950, K.stubble, K.stubbleD, 9); stubble(c, 1010, 1900, K.stubbleD, 7);
  ROWS.forEach(([y, h, , seed], ri) => {
    windrow(c, env, -40, 1120, y, h, seed);
    const front = fireFront(f, 2 - ri), dir = ri === 2 ? 1 : 1; void dir;
    if (f >= 165 + (2 - ri) * 9) { for (let x = 380 - (2 - ri) * 260; x < front; x += 46 * (0.6 + ri * 0.2)) { const age = (front - x) / 300; flame(c, x, y - h * 0.4, (40 + ri * 40) * Math.min(1, age + 0.3), f, x * 0.07 + ri); } smokeColumn(c, (front + 380) / 2, y - 120, f, clamp(burn * 1.4), K.smokeL, 50 + ri, 0.7 + ri * 0.3, 1.2); }
  });
  const lower = ease.io(ramp(f, 150, 166));
  dadaji(c, env, 250, 1500, 1.2, { f, blink: f % 80 > 74, armR: lerp(0.35, 0.95, lower), armL: 0.12, torch: clamp(ramp(f, 98, 112)), tilt: lerp(0, 0.08, lower) });
  c.restore();
};

// ---------------------------------------------------------------- C1 · Everyone did. The sky stayed grey for weeks (221-321)
const FAR: [number, number][] = [[120, 228], [330, 236], [560, 244], [780, 232], [960, 250], [460, 256], [880, 262]];
const shotC1 = (c: Ctx, f: number, env: Env) => {
  const t = (f - 221) / 100; c.save(); push(c, ease.io(t), 0.04);
  const grey = ease.io(ramp(f, 262, 300)), m = blendMood(MOOD.eve, MOOD.smog, grey);
  landscape(c, env, f, m, 1060, mix(K.stubble, "#B6AC8E", grey), mix(K.paper, "#D2CEC3", grey));
  fieldRows(c, 1060, 1950, mix(K.stubble, "#B6AC8E", grey), mix(K.stubbleD, "#A59C80", grey), 9);
  FAR.forEach(([x, at], i) => { const on = ramp(f, at, at + 10); if (on <= 0) return; const y = 1080 + (i % 3) * 26; smokeColumn(c, x, y - 30, f, on, mix(K.smokeL, K.smoke, grey), 70 + i, 1.1, 0.9); for (let k = -2; k <= 2; k++) flame(c, x + k * 22, y, 34 * on, f, i + k); });
  // the smoke settles into a grey lid over everything
  if (grey > 0) { [[0.0, 820], [0.25, 650], [0.5, 480]].forEach(([d, y], i) => { const g = clamp((grey - (d as number)) * 2); c.globalAlpha = 0.55 * g; poly(c, smooth([[-60, (y as number) + 140], [-60, (y as number) - 60 * g], [300, (y as number) - 90 * g], [700, (y as number) - 40 * g], [1140, (y as number) - 100 * g], [1140, (y as number) + 140]], false, 8)); fill(c, i % 2 ? "#A9A59A" : "#B9B5AA"); }); c.globalAlpha = 1; }
  tree(c, env, 110, 1560, 1.25, f, mix(K.leaf, "#6F7A62", grey), mix(K.forest2, "#56604C", grey));
  house(c, env, 640, 1560, 360, 260, 0, f);
  c.restore();
};

// ---------------------------------------------------------------- C2 · we coughed our way through Diwali (321-401)
const shotC2 = (c: Ctx, f: number, env: Env) => {
  const t = (f - 321) / 80; c.save(); push(c, ease.io(t), 0.05, 560, 1250);
  const m: Mood = { sky: "#77756E", skyL: "#8C8A82", sun: "#B9A98A", glow: "#9C9585", far: "#6E6D66", mid: "#66665E", tint: 1 };
  sky(c, m, 1150); circ(c, 830, 420, 60); fill(c, "#A8A08C");
  ridge(c, [[-50, 1080], [300, 1020], [700, 1060], [1130, 1010]], 1160, m.far);
  c.fillStyle = "#8B8778"; c.fillRect(-60, 1150, 1200, 900); c.fillStyle = "#7D7A6C"; c.fillRect(-60, 1460, 1200, 600);
  const lit = (i: number) => ease.out(ramp(f, 352 + i * 7, 362 + i * 7));
  house(c, env, -40, 1460, 330, 300, lit(0), f); house(c, env, 330, 1470, 300, 270, lit(1), f); house(c, env, 690, 1460, 380, 320, lit(2), f);
  // haze drifting across, in front of the lamps
  [[1000, 0.35, 0.8], [1250, 0.28, -0.6], [1520, 0.22, 0.5]].forEach(([y, a, sp], i) => { c.globalAlpha = a as number; const dx = ((f * (sp as number)) % 400) - 200; poly(c, smooth([[-200 + dx, (y as number) + 60], [100 + dx, (y as number) - 30], [500 + dx, (y as number) + 20], [900 + dx, (y as number) - 40], [1400 + dx, (y as number) + 10], [1400 + dx, (y as number) + 120], [-200 + dx, (y as number) + 120]], false, 8)); fill(c, i % 2 ? "#A5A296" : "#B3B0A4"); });
  c.globalAlpha = 1;
  // the boy coughs: three jolts
  const cg = [336, 346, 356].reduce((a, s) => a + Math.max(0, 1 - Math.abs(f - s) / 5), 0);
  kid(c, env, 560, 1640, 1.55, { lean: 0.12 * cg, armR: lerp(0.15, -2.3, clamp(cg * 1.6)), armL: 0.2, mouth: cg > 0.3 ? 1 : 0, blink: cg > 0.5, tilt: 0.12 * cg });
  [336, 346, 356].forEach((s, i) => { const u = ramp(f, s, s + 22); if (u <= 0 || u >= 1) return; c.globalAlpha = 1 - u; for (let k = 0; k < 3; k++) { circ(c, 640 + u * 90 + k * 18, 1215 - u * 40 - k * 14, 10 + u * 18 - k * 3); fill(c, "#D7D3C8"); } c.globalAlpha = 1; void i; });
  c.restore();
};

// ---------------------------------------------------------------- D · I asked him once why. "Beta, who's going to buy straw?" (401-583)
const talk = (f: number, a: number, b: number) => (f >= a && f < b ? Math.abs(Math.sin(f * 0.9)) : 0);
const shotD = (c: Ctx, f: number, env: Env) => {
  const t = (f - 401) / 182; c.save(); push(c, ease.io(t), 0.06, 560, 1100);
  const m = MOOD.eve; landscape(c, env, f, m, 1120, "#B9A774");
  c.fillStyle = "#A99766"; c.fillRect(-60, 1300, 1200, 700);
  tree(c, env, 860, 1330, 1.9, f);
  charpai(c, env, 170, 1405, 700);
  const shrug = ease.out(ramp(f, 528, 540)) * (1 - ease.io(ramp(f, 566, 580)));
  kid(c, env, 360, 1405, 1.3, { sit: true, tilt: 0.12, mouth: talk(f, 405, 470), blink: f % 60 > 55, armL: 0.25, armR: 0.25 });
  dadaji(c, env, 640, 1405, 1.15, { sit: true, f, mouth: talk(f, 482, 520) + talk(f, 524, 562), blink: f % 75 > 70, tilt: -0.05 + shrug * 0.08, armL: 0.25 + shrug * 0.9, armR: 0.25 + shrug * 0.9 });
  // his answer as a speech bubble: a bale, a rupee, a question
  const b = ease.back(ramp(f, 520, 532)) * (1 - ramp(f, 576, 583));
  if (b > 0) {
    c.save(); c.translate(700, 520); c.scale(b, b);
    rr(c, -230, -110, 460, 220, 60); fill(c, K.paper); poly(c, [[-60, 100], [20, 100], [-70, 180]]); fill(c, K.paper);
    bale(c, env, -120, 40, 0.85, -0.08, 9);
    c.fillStyle = K.forest; c.font = "900 120px Archivo"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("₹?", 90, 6);
    c.restore();
  }
  c.restore();
};

// ---------------------------------------------------------------- E · Last October, I baled ours instead (583-665)
const tx = (f: number) => lerp(260, 900, ease.out(ramp(f, 583, 675)));
const EJECT = [602, 620, 638, 656];
const shotE = (c: Ctx, f: number, env: Env) => {
  const t = (f - 583) / 82; c.save(); push(c, ease.io(t), 0.04, 540, 1300);
  landscape(c, env, f, MOOD.day, 1000, K.stubble);
  fieldRows(c, 1000, 1950, K.stubble, K.stubbleD, 9); stubble(c, 1010, 1900, K.stubbleD, 9);
  const x = tx(f), s = 0.82, by = 1400;
  // the windrow ahead of the baler is still there; behind it, picked up
  c.save(); c.beginPath(); c.rect(x - 330 * s + 80 * s, 0, 2000, 2000); c.clip(); windrow(c, env, -60, 1140, by - 4, 40, 12); c.restore();
  EJECT.forEach((at, i) => { if (f < at) return; const ex = tx(at) - 545 * s, u = ramp(f, at, at + 10); const yy = by - 70 * s * (1 - u) + Math.sin(u * Math.PI) * -40; bale(c, env, ex, yy + 4, 0.85, (1 - u) * 0.6, 20 + i); });
  baler(c, env, x - 380 * s, by, s, x, f, 1);
  tractor(c, env, x, by, s, x, f, (cc) => grandson(cc, env, 0, 0, 0.62, { upper: true, armL: 0.3, armR: -0.5 }), 0.8);
  c.restore();
};

// ---------------------------------------------------------------- F · A pellet plant two hours away bought all of it (665-767)
const ROAD: P[] = [[250, 1340], [380, 1300], [560, 1250], [640, 1170], [600, 1090], [700, 1030], [820, 1010]];
const roadAt = (u: number): P => { const pts = smooth(ROAD, false, 12); const i = clamp(u) * (pts.length - 1), a = Math.floor(i), b = Math.min(pts.length - 1, a + 1), k = i - a; return [lerp(pts[a][0], pts[b][0], k), lerp(pts[a][1], pts[b][1], k)]; };
const shotF = (c: Ctx, f: number, env: Env) => {
  const t = (f - 665) / 102; c.save(); push(c, ease.io(t), 0.04, 540, 1150);
  landscape(c, env, f, MOOD.day, 920, K.paddyL);
  c.fillStyle = "#86BE6C"; c.fillRect(-60, 1080, 1200, 900); c.fillStyle = K.stubble; poly(c, [[-60, 1260], [520, 1220], [600, 1500], [-60, 1560]]); c.fill();
  ribbon(c, smooth(ROAD, false, 12), 44, "#E2CB97"); ribbon(c, smooth(ROAD, false, 12), 6, "#F5EAD0");
  plant(c, env, 700, 1030, 0.62, f, ramp(f, 735, 745), 0.4 + 0.5 * ramp(f, 735, 750));
  pelletHeap(c, 980, 1036, 0.7, ease.out(ramp(f, 742, 767)), 5);
  // the stack at the farm: six bales, loaded away once it is sold
  const sold = ramp(f, 716, 740);
  const stack: [number, number][] = [[120, 1400], [230, 1400], [340, 1400], [175, 1330], [285, 1330], [230, 1260]];
  stack.forEach(([x, y], i) => { const go = ease.in(ramp(f, 716 + (5 - i) * 4, 728 + (5 - i) * 4)); if (go >= 1) return; bale(c, env, x + go * 140, y - go * 60, 0.72 * (1 - go * 0.6), 0, 80 + i); });
  // the truck goes there and back once
  const u = f < 716 ? ease.io(ramp(f, 668, 712)) : 1 - ease.io(ramp(f, 742, 767)), [px, py] = roadAt(u), sc = lerp(0.36, 0.16, u);
  truckSide(c, env, px, py + 10, sc, f * 4, f, f < 716 ? 0 : 1);
  // "two hours"
  const pill = ease.back(ramp(f, 690, 700)); if (pill > 0) { c.save(); c.translate(380, 1120); c.scale(pill, pill); rr(c, -150, -46, 300, 92, 46); fill(c, K.forest); circ(c, -92, 0, 26); fill(c, K.paper); c.fillStyle = K.forest; c.fillRect(-94, -18, 5, 20); c.fillRect(-94, -2, 18, 5); c.fillStyle = K.paper; c.font = "800 44px Archivo"; c.textAlign = "left"; c.textBaseline = "middle"; c.fillText("2 HRS", -54, 3); c.restore(); }
  // the stamp
  const st = ease.back(ramp(f, 718, 728)); if (st > 0) { c.save(); c.translate(250, 1260); c.rotate(-0.16); c.scale(st * 1.0, st * 1.0); rr(c, -170, -58, 340, 116, 18); fill(c, K.harvest); rr(c, -156, -44, 312, 88, 12); fill(c, K.harvestD); rr(c, -148, -36, 296, 72, 10); fill(c, K.harvest); c.fillStyle = K.forest; c.font = "900 58px Archivo"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("ALL SOLD", 0, 4); c.restore(); }
  c.restore();
};

// ---------------------------------------------------------------- G · Dadaji watched the truck leave. He didn't say much. (767-863)
const shotG = (c: Ctx, f: number, env: Env) => {
  const t = (f - 767) / 96; c.save(); push(c, ease.io(t), 0.05, 600, 1100);
  const m = MOOD.eve; landscape(c, env, f, m, 1000, "#B8A56E");
  fieldRows(c, 1000, 1950, "#B8A56E", "#A8955F", 9);
  poly(c, [[690, 1000], [712, 1000], [1160, 1950], [330, 1950]]); fill(c, "#D9C08F"); poly(c, [[698, 1000], [704, 1000], [790, 1950], [740, 1950]]); fill(c, "#EAD8AE");
  const u = ease.in(ramp(f, 772, 860)), [vx, vy] = [701, 1000];
  truckRear(c, env, lerp(760, vx, u), lerp(1500, vy + 6, u), lerp(0.95, 0.04, u), f);
  // the gate pillar he leans on
  rr(c, 40, 1000, 150, 560, [8, 8, 0, 0]); fill(c, K.brick); rr(c, 120, 1000, 70, 560, [0, 8, 0, 0]); fill(c, K.brickD); rr(c, 28, 980, 174, 34, 6); fill(c, "#E5D3B0");
  rr(c, 40, 1000, 150, 560, 0); grain(c, env, 0.4, 40, 1000, 190, 1560);
  c.fillStyle = K.brickD; for (let r = 0; r < 9; r++) c.fillRect(40, 1050 + r * 58, 80, 5);
  dadaji(c, env, 360, 1720, 1.35, { back: true, f, armL: 0.55, armR: 0.1, tilt: ease.io(ramp(f, 826, 846)) * -0.08 });
  c.restore();
};

// ---------------------------------------------------------------- H1 · He wasn't wrong, you know. (863-908)
const shotH1 = (c: Ctx, f: number, env: Env) => {
  const t = (f - 863) / 45; c.save(); push(c, ease.io(t), 0.04, 540, 900);
  const m = MOOD.eve; sky(c, m, 1300); sun(c, m, 260, 520, 110, f); clouds(c, f, K.paper, CL);
  ridge(c, [[-50, 1220], [300, 1150], [700, 1200], [1130, 1130]], 1320, m.far); c.fillStyle = "#B8A56E"; c.fillRect(-60, 1300, 1200, 700);
  dadaji(c, env, 540, 2050, 2.45, { f, blink: f > 884 && f < 889, tilt: 0.03 });
  c.restore();
};

// ---------------------------------------------------------------- H2 + I · the map: farms alone, then connected (908-1182)
const FARMS: P[] = [[300, 760], [470, 690], [640, 780], [780, 900], [380, 950], [560, 1000], [720, 1080], [300, 1140], [470, 1210], [640, 1260], [820, 1210], [420, 1380]];
const FACT: P[] = [[150, 620], [930, 760], [140, 1290], [930, 1340], [620, 560]];
const landShape: P[] = [[220, 600], [520, 520], [760, 600], [900, 760], [940, 1000], [920, 1240], [800, 1420], [560, 1480], [320, 1420], [190, 1220], [170, 960], [180, 760]];
const nearest = (p: P) => FACT.reduce((a, q) => (Math.hypot(q[0] - p[0], q[1] - p[1]) < Math.hypot(a[0] - p[0], a[1] - p[1]) ? q : a), FACT[0]);
const farmIcon = (c: Ctx, env: Env, x: number, y: number, s: number, glow: number) => { circ(c, x, y, 46 * s); fill(c, mix("#DCD3BD", K.harvest, glow)); bale(c, env, x, y + 18 * s, 0.42 * s, 0, 3); };
const factoryIcon = (c: Ctx, x: number, y: number, s: number, f: number, puff: number) => {
  c.save(); c.translate(x, y); c.scale(s, s);
  if (puff > 0) { c.globalAlpha = 0.7 * puff; circ(c, 30, -92 - (f % 30), 14 + (f % 30) * 0.4); fill(c, "#D6E3DA"); c.globalAlpha = 1; }
  circ(c, 0, 0, 58); fill(c, K.forest); poly(c, [[-34, 26], [-34, -6], [-14, -22], [-14, -6], [6, -22], [6, -6], [34, -6], [34, 26]]); fill(c, K.paper); c.fillStyle = K.paper; c.fillRect(20, -46, 12, 40);
  c.restore();
};
const shotMap = (c: Ctx, f: number, env: Env) => {
  const conn = f >= 1011, t = (f - 908) / 274; c.save(); push(c, ease.io(t), 0.05, 540, 1000);
  c.fillStyle = K.paper; c.fillRect(-60, -60, 1200, 2040);
  // faint grid of a printed map
  c.fillStyle = "#ECE9E0"; for (let x = 0; x < 1100; x += 90) c.fillRect(x, 0, 3, 1920); for (let y = 0; y < 1920; y += 90) c.fillRect(0, y, 1080, 3);
  spoly(c, landShape, 8); fill(c, "#BFDDB9"); spoly(c, landShape, 8); grain(c, env, 0.25, 170, 520, 940, 1480);
  c.save(); spoly(c, landShape, 8); c.clip(); c.fillStyle = "#AED3A7"; for (let i = 0; i < 14; i++) { c.save(); c.translate(560, 1000); c.rotate(-0.5); c.fillRect(-900, -700 + i * 100, 1800, 44); c.restore(); } c.restore();
  const lonely = !conn ? ramp(f, 960, 990) : 0;
  // farms that cannot find anyone: a searching ring that finds nothing
  FARMS.forEach((p, i) => {
    const pop = ease.back(ramp(f, 910 + i * 3, 922 + i * 3));
    if (!conn) { const per = 40, u = ((f + i * 7) % per) / per; c.globalAlpha = (1 - u) * 0.5 * (1 - lonely); circ(c, p[0], p[1], 46 + u * 70); circ(c, p[0], p[1], 46 + u * 70); c.fillStyle = "rgba(201,143,46,0.35)"; c.fill(); c.globalAlpha = 1; }
    if (conn) { const q = nearest(p), g = ease.io(ramp(f, 1077 + i * 2, 1105 + i * 2)); if (g > 0) { const mid: P = [lerp(p[0], q[0], g), lerp(p[1], q[1], g)]; ribbon(c, [p, mid], 9, K.forest2); if (g >= 1) { const u = ((f * 1.2 + i * 13) % 40) / 40; circ(c, lerp(p[0], q[0], u), lerp(p[1], q[1], u), 9); fill(c, K.harvest); } } }
    c.save(); c.globalAlpha = conn ? 1 : 1 - lonely * 0.45; farmIcon(c, env, p[0], p[1], pop, conn ? ramp(f, 1090, 1110) : 0); c.restore();
  });
  if (conn) FACT.forEach((q, i) => { const pop = ease.back(ramp(f, 1024 + i * 7, 1036 + i * 7)); if (pop > 0) factoryIcon(c, q[0], q[1], pop, f + i * 6, ramp(f, 1124, 1134)); });
  c.restore();
  if (conn) { const v = ease.out(ramp(f, 1013, 1025)); c.save(); c.globalAlpha = v; c.translate(0, (1 - v) * 20); c.fillStyle = K.forest; c.font = "900 84px Archivo"; c.textAlign = "center"; c.fillText("IndiaBiomass", 540, 340); c.fillStyle = K.harvestD; c.font = "700 34px Archivo"; c.fillText("FARMS  ·  FACTORIES  ·  ONE MARKET", 540, 400); c.restore(); }
  else { const v = ease.out(ramp(f, 966, 978)); if (v > 0) { c.save(); c.globalAlpha = v; c.fillStyle = K.forest; c.font = "900 76px Archivo"; c.textAlign = "center"; c.fillText("NO BUYER.", 540, 380); c.fillText("NO MARKET.", 540, 470); c.restore(); } }
};

// ---------------------------------------------------------------- assembly
const SHOTS: [string, number, number, (c: Ctx, f: number, env: Env) => void][] = [
  ["A", 0, 84, shotA], ["B", 84, 221, shotB], ["C1", 221, 321, shotC1], ["C2", 321, 401, shotC2], ["D", 401, 583, shotD],
  ["E", 583, 665, shotE], ["F", 665, 767, shotF], ["G", 767, 863, shotG], ["H1", 863, 908, shotH1], ["map", 908, FIN, shotMap],
];
// cuts land on the voice's phrases, not a beat grid, so the film is one shot that picks its scene by frame
const draw = (ctx: Ctx, f: number, env: Env) => { ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0); const sc = SHOTS.find(([, a, b]) => f >= a && f < b) ?? SHOTS[SHOTS.length - 1]; sc[3](ctx, f, env); caption(ctx, f, CUES, 1500); };
const shots: Shot[] = [{ id: "reel", start: 0, end: FIN, draw }];

export const reel10: Film = {
  meta: { title: "Dadaji vs me · IndiaBiomass", W: 1080, H: 1920, fps: 30, bpm: 90, durationFrames: FIN, kind: "story" },
  assets: { images: {} },
  shots,
};
