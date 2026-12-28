import React from 'react';
import {Img, staticFile} from 'remotion';
import FLEET from './fleet.json';
import {Bloom, Cam, Debris, Drop, Fill, INK, IO, L, LAND, LIN, M, mv, OUT, PH, PW, Rope, Seq, SOFT, useF, Water, x} from './kit';

// 1. A hook goes tight on something below the horizon. It is the sun.
export const Open: React.FC = () => {
  const f = useF(), rise = mv(f, 52, 150, 545, 0, SOFT), warm = mv(f, 66, 140, 0, 1, SOFT), s = mv(f, 30, 112, 3.8, 1, SOFT), hz = 980, near = 1 - mv(f, 34, 52, 0, 1, SOFT), cy = 643 + rise, glow = mv(f, 40, 130, 0.25, 1, SOFT);
  return (
    <Fill style={{background: '#050B2E'}}>
      <Cam s={s} fx={516} fy={880} dy={mv(f, 30, 112, -180, 0, SOFT)}>
        <L n="o_a.jpg" /><L n="o_b.jpg" o={warm} />
        <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: hz, overflow: 'hidden'}}>
          <Bloom cx={512} cy={cy} r={620} o={glow * 0.55} /><Bloom cx={512} cy={cy} r={330} o={glow * 0.8} c="255,120,20" />
        </div>
      </Cam>
      <Digits f={f} />
      <Cam s={s} fx={516} fy={880} dy={mv(f, 30, 112, -180, 0, SOFT)}>
        <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: hz, overflow: 'hidden'}}>
          <Rope x1={513} y1={200} x2={506} y2={378 + rise} w={1.7} /><Rope x1={517} y1={200} x2={511} y2={378 + rise} w={1.7} />
          <L n="o_sun.png" px={512.5 - 173} py={643 - 173 + rise} /><L n="o_hook.png" px={400} py={340 + rise} style={{width: 230}} />
        </div>
        <Water n="o_b.jpg" f={f} y={hz + 4} o={0.5 * warm} />
        <SunMirror f={f} hz={hz} cy={cy} />
        <L n="o_cNr.png" o={1 - warm} /><L n="o_cDr.png" o={warm} /><L n="o_cN.png" /><L n="o_cD.png" o={warm} />
      </Cam>
      {near > 0 && <Fill style={{opacity: near}}><Cam s={1.06 + f * 0.0035} fx={540} fy={640} dy={26 - f * 1.1} r={0.5 * Math.sin(f / 20)}><L n="o_close.jpg" /></Cam></Fill>}
      <Logo f={f} at={114} />
      <Drop at={128} size={84} top={1222} light soft>The year in review</Drop>
    </Fill>
  );
};
// the client's logo, uncovered from below like the words
const Logo: React.FC<{f: number; at: number}> = ({f, at}) => f < at ? null : <div style={{position: 'absolute', left: M, top: 1062, width: 900, height: 146, overflow: 'hidden'}}><Img src={x('logo_w.png')} style={{width: 900, display: 'block', transform: `translateY(${mv(f, at, at + 26, 112, 0, OUT)}%)`}} /></div>;
const Digits: React.FC<{f: number}> = () => <Drop at={84} size={380} top={64} center dur={34}>2026</Drop>;
// the sun's reflection, cut into thin rows that slide against each other
const SunMirror: React.FC<{f: number; hz: number; cy: number}> = ({f, hz, cy}) => {
  const c = 2 * hz - cy, n = 36, h = (PH - hz) / n;
  return <div style={{position: 'absolute', left: 0, top: hz, width: PW, height: PH - hz, opacity: 0.8, filter: 'blur(1.6px)'}}>
    {Array.from({length: n}, (_, i) => { const y = hz + i * h; if (y + h < c - 176) return null; const w = 1 + i * 0.32;
      return <div key={i} style={{position: 'absolute', left: 0, top: i * h, width: PW, height: h + 0.8, overflow: 'hidden'}}><Img src={x('o_sun.png')} style={{position: 'absolute', left: 512.5 - 173 + w * Math.sin(i * 1.25 + f / 6), top: c - 173 - y, transform: 'scaleY(-1)'}} /></div>; })}
  </div>;
};

// 2. One continuous climb up the real 900-ton crane, 1967 to 2026, and out above the clouds.
export const History: React.FC = () => {
  const f = useF(), up = mv(f, -13, 108, 0, 1, (n) => n * n * (1.9 - 0.9 * n)), k = 1.32, yr = Math.round(1967 + 59 * mv(f, 14, 88, 0, 1, LIN)), fog = mv(f, 84, 101, 0, 1, SOFT) - mv(f, 102, 118, 0, 1, SOFT), above = f >= 102, s2 = mv(f, 102, 200, 0, 1, OUT);
  return (
    <Fill style={{background: '#0A3E9E'}}>
      {!above ? <Cam>
        <Img src={x('h_sky.jpg')} style={{position: 'absolute', left: -170, top: -760 + up * 760, width: PW * 1.3, height: PH * 1.56}} />
        <Img src={x('h_crane.png')} style={{position: 'absolute', maxWidth: 'none', left: -236 - up * 60, top: PH + 190 - 2484 * k + up * 1900, width: 1135 * k, height: 2484 * k}} />
        <L n="h_cloud.png" py={-1500 + up * 1750} px={-250} style={{width: PW * 1.5}} />
        <L n="h_cloud.png" py={-2300 + up * 2500} px={-600} style={{width: PW * 2.2, transform: 'scaleX(-1)'}} />
      </Cam> : <Cam s={1.1 - 0.1 * s2} fy={900}>
        <L n="h_top.jpg" />
        <div style={{position: 'absolute', inset: 0, WebkitMaskImage: 'linear-gradient(180deg,#000 1010px,transparent 1130px)', maskImage: 'linear-gradient(180deg,#000 1010px,transparent 1130px)'}}>
          <Img src={x('h_crane.png')} style={{position: 'absolute', maxWidth: 'none', left: 598, top: 735 - 440 * s2, width: 1135 * 0.98, height: 2484 * 0.98, filter: 'brightness(.86) saturate(1.05)'}} />
        </div>
        <L n="h_cloud.png" py={960 + 40 * s2 + 0} px={-120 + f * 0.6} o={0.0} />
      </Cam>}
      {!above && f > -6 && <div style={{opacity: 1 - mv(f, 84, 96, 0, 1, SOFT)}}><Drop at={-8} size={250} top={120} soft>{String(yr)}</Drop></div>}
      <Fill style={{background: '#F4F7FD', opacity: fog}} />
      <Drop at={110} size={470} top={70} soft>59</Drop>
      <Drop at={118} size={116} top={500} soft>years of</Drop>
      <Drop at={124} size={116} top={616} soft>heavy lifting</Drop>
    </Fill>
  );
};

// 3. Thirty-five of them. The camera backs away down the line and they keep coming.
const FL: Record<string, [number, number]> = FLEET as any;
const N = Object.keys(FL), RIGHT = N.filter((n) => n.includes('435') || n.includes('335')), REST = N.filter((n) => !RIGHT.includes(n) && n !== 'xcmg-xca900l8-1');
type Unit = {n: string; X: number; d: number};
const UNITS: Unit[] = (() => {
  const u: Unit[] = []; let a = 0, b = 0; const rows: [number, number[]][] = [[1.95, [-350, 350]], [2.65, [-470, -190, 195, 480]], [3.5, [-545, -330, -112, 115, 335, 548]], [4.6, [-510, -340, -170, 0, 170, 340, 510]], [5.9, [-525, -375, -225, -75, 75, 225, 375, 525]], [7.4, [-400, -265, -130, 0, 130, 265, 400]]];
  rows.forEach(([d, xs]) => xs.forEach((X) => { const n = X > 300 && b < 2 && d < 3 ? RIGHT[b++ % RIGHT.length] : REST[a++ % REST.length], e = d + (Math.abs(X) % 7) * 0.02; u.push({n, X: X * e, d: e}); }));
  return u.slice(0, 34).sort((p, q) => q.d - p.d);
})();
const Truck: React.FC<{u: Unit; c: number}> = ({u, c}) => {
  const d = u.d - c; if (d < 0.24) return null;
  const w0 = u.n.startsWith('sany-sac-7000') ? 860 : 760, w = w0 / d, [iw, ih] = FL[u.n], h = (w * ih) / iw, cx = 561 + u.X / d, y = 846 + 545 / d, o = Math.min(1, (d - 0.24) / 0.12); if (cx + w / 2 < -20 || cx - w / 2 > PW + 20) return null;
  const haze = Math.min(0.42, Math.max(0, (d - 2) * 0.075));
  return <div style={{position: 'absolute', left: cx - w / 2, top: y - h, width: w, height: h, opacity: o, filter: haze > 0.02 ? `brightness(${1 + haze * 0.5}) saturate(${1 - haze * 0.6}) contrast(${1 - haze * 0.5})` : undefined}}>
    <Img src={x(`f_${u.n}.png`)} style={{position: 'absolute', left: 0, top: h * 0.975, width: w, height: h, transform: 'scaleY(-1)', opacity: 0.36, WebkitMaskImage: 'linear-gradient(0deg,#000 0%,transparent 60%)', maskImage: 'linear-gradient(0deg,#000 0%,transparent 60%)'}} />
    <div style={{position: 'absolute', left: '4%', right: '0%', bottom: -h * 0.03, height: h * 0.11, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(12,26,70,.55), transparent)'}} />
    <Img src={x(`f_${u.n}.png`)} style={{position: 'absolute', inset: 0, width: w, height: h}} />
  </div>;
};
// the 900-tonner, up front: it fills the frame from edge to edge
const Flagship: React.FC<{x: number}> = ({x: dx}) => {
  const [iw, ih] = FL['xcmg-xca900l8-1'], w = 1090, h = (w * ih) / iw, gy = h * 0.815, g = 1290, l = 60 + dx, src = x('f_xcmg-xca900l8-1.png');
  return <div style={{position: 'absolute', left: l, top: g - gy, width: w, height: h}}>
    <div style={{position: 'absolute', left: 0, top: gy, width: w, height: 190, overflow: 'hidden', opacity: 0.45, WebkitMaskImage: 'linear-gradient(180deg,#000,transparent)', maskImage: 'linear-gradient(180deg,#000,transparent)'}}><Img src={src} style={{position: 'absolute', left: 0, bottom: 190 - gy, width: w, height: h, transform: 'scaleY(-1)', transformOrigin: `50% ${gy}px`, top: -gy, bottom: undefined} as any} /></div>
    <div style={{position: 'absolute', left: w * 0.27, right: 0, top: gy - 34, height: 62, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(10,20,60,.7), transparent)'}} />
    <Img src={src} style={{position: 'absolute', inset: 0, width: w, height: h, filter: 'contrast(1.06) saturate(1.08)'}} />
  </div>;
};
export const Fleet: React.FC = () => {
  const f = useF(), c = mv(f, -13, 104, 6.6, 0, (n) => 1 - (1 - n) ** 2.1), hero = mv(f, 48, 96, 1500, 0, LAND), n = Math.round(mv(f, 4, 98, 1, 35, (t) => t ** 0.8));
  return (
    <Fill style={{background: '#2F6FD0'}}>
      <Cam s={1.03 - 0.03 * mv(f, 0, 160, 0, 1, LIN)} fy={846}>
        <L n="salt.jpg" /><Water n="salt.jpg" f={f} y={850} o={0.4} />
        {UNITS.map((u, i) => <Truck key={i} u={u} c={c} />)}
        <Flagship x={hero} />
      </Cam>
      <Drop at={2} size={420} top={46} soft>{String(n).padStart(2, '0')}</Drop>
      <Drop at={8} size={132} top={84} left={594} soft>cranes</Drop>
      <Drop at={84} size={92} top={236} left={598} light soft>2 new</Drop>
      <Drop at={90} size={92} top={330} left={598} light soft>in 2026</Drop>
    </Fill>
  );
};

// 4. The country itself, in real relief. The camera climbs off the southern coast and their cranes go up city by city.
export const India: React.FC = () => {
  const f = useF();
  return <Fill style={{background: '#2F7FE0'}}><Seq n="gi" f={f} /><Fill style={{background: 'linear-gradient(180deg, rgba(16,66,170,.62) 0%, rgba(16,66,170,.3) 20%, transparent 34%)', opacity: mv(f, 20, 60, 0, 1, SOFT)}} /><Drop at={40} size={230} top={84} center soft>Pan India</Drop></Fill>;
};

// 5. Pull back from one job to all of them, hung in the air down an avenue of cables.
const CARDS = (() => { const o: {x: number; y: number; w: number; d: number}[] = [];
  ([[4, 236, 36, 20, 1], [5, 178, 356, 28, 1.3], [7, 124, 604, 26, 1.8], [9, 90, 780, 26, 2.4]] as const).forEach(([n, w, y, g, d], r) => { const t = n * w + (n - 1) * g; for (let i = 0; i < n; i++) o.push({x: 540 - t / 2 + i * (w + g), y: y + ((i * 37 + r * 11) % 3) * (14 / d), w, d}); }); return o; })();
const ORDER = [1, 0, 2, 3, ...Array.from({length: 21}, (_, i) => i + 4)];
export const Sites: React.FC = () => {
  const f = useF(), e = mv(f, 16, 104, 0, 1, SOFT), c0 = 1 - 236 / 1080, c = c0 * (1 - e), hero = CARDS[1], hx = hero.x + hero.w / 2, hy = hero.y + (hero.w * 1.25) / 2, VX = 540, VY = 975;
  const px = (540 - hx) * (1 - e), pz = 1 / (1 - c), sx0 = VX + (hx - VX) * pz, sy0 = VY + (hy - VY) * pz, panX = (540 - sx0) * (1 - e) ** 0.9, panY = (675 - sy0) * (1 - e) ** 0.9; void px;
  return (
    <Fill style={{background: '#8FB9EA'}}>
      <Img src={x('salt.jpg')} style={{position: 'absolute', maxWidth: 'none', left: -120, width: 1320, height: 1650, top: VY - 994 + panY * 0.06}} />
      {CARDS.map((k, i) => ({k, s: ORDER.indexOf(i)})).sort((a, b) => b.k.d - a.k.d).map(({k, s}) => {
        const z = k.d / (k.d - c), w = k.w * z, h = w * 1.25, X = VX + (k.x + k.w / 2 - VX) * z + panX, Y = VY + (k.y + (k.w * 1.25) / 2 - VY) * z + panY; if (X + w < -40 || X - w > 1120 || Y - h > 1400) return null;
        const r = (s === 0 ? e : 1) * 1.3 * Math.sin(f / 19 + s * 1.9) * (1 - 0.5 * e), b = Math.max(1.5, 5 * z * (k.w / 236)) * (s === 0 ? e : 1), wire = Math.max(1.2, 2.4 * z / k.d);
        return <div key={s} style={{position: 'absolute', left: X - w / 2, top: Y - h / 2, width: w, height: h, transformOrigin: `50% -${1500}px`, transform: `rotate(${r}deg)`, filter: k.d > 1.5 ? `brightness(${1 + (k.d - 1) * 0.05}) contrast(${1 - (k.d - 1) * 0.07})` : undefined}}>
          {[0.16, 0.84].map((q) => <div key={q} style={{position: 'absolute', left: `${q * 100}%`, bottom: '100%', width: wire, height: 2600, background: '#27304a', opacity: 0.85}} />)}
          <div style={{position: 'absolute', inset: -b, background: '#fff', boxShadow: `0 ${18 * z / k.d}px ${40 * z / k.d}px rgba(10,30,80,.32)`}} />
          <Img src={x(`s_${String(s).padStart(2, '0')}.jpg`)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>;
      })}
      <Drop at={74} size={350} top={990} color={INK}>25</Drop>
      <Drop at={80} size={136} top={1034} left={524} color={INK}>project</Drop>
      <Drop at={86} size={136} top={1168} left={524} color={INK}>sites</Drop>
    </Fill>
  );
};

// 6. The 900-ton crane picks up a mountain. Then the real thing.
export const Lift: React.FC = () => {
  const f = useF();
  if (f >= 126) return <Reel f={f - 126} />;
  const dy = mv(f, 6, 118, 268, 46, SOFT), g = 1122, k = 0.74, mx = 656 - 430 * k, my = 540 - 5 * k + dy, mir = 2 * g - my;
  const Mount = <Img src={x('l_mount.png')} style={{position: 'absolute', maxWidth: 'none', left: mx, top: my, width: 797 * k, height: 480 * k}} />;
  return (
    <Fill style={{background: '#2F6FD0'}}>
      <Cam s={mv(f, -13, 118, 1.3, 1, SOFT)} fx={880} fy={1060}>
        <L n="l_bg.jpg" /><Water n="l_bg.jpg" f={f} y={g} o={0.4} />
        <div style={{position: 'absolute', left: 0, top: g, width: PW, height: PH - g, overflow: 'hidden', opacity: 0.42, filter: 'blur(2px)'}}><Img src={x('l_mount.png')} style={{position: 'absolute', maxWidth: 'none', left: mx, top: mir - 480 * k - g, width: 797 * k, height: 480 * k, transform: 'scaleY(-1)'}} /></div>
        <L n="l_crane_r.png" /><L n="l_crane.png" />
        <Rope x1={653} y1={56} x2={653} y2={544 + dy} w={2} /><Rope x1={659} y1={56} x2={659} y2={544 + dy} w={2} />
        <Debris f={f} x0={mx + 90} x1={mx + 520} y={885 + dy} floor={g + 6} n={150} a={12} b={112} color="#4a4644" />
        <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: g + 4, overflow: 'hidden'}}>{Mount}</div>
      </Cam>
      <Drop at={26} size={300} top={62} fit={520} soft>900</Drop>
      <Drop at={34} size={112} top={344} fit={520} soft>ton crane</Drop>
      <Drop at={56} size={92} top={464} fit={520} light soft>150 m reach</Drop>
    </Fill>
  );
};
const Reel: React.FC<{f: number}> = ({f}) => {
  const i = f < 54 ? 0 : f < 99 ? 1 : 2, t = f - [0, 54, 99][i], n = Math.min(46, Math.floor(t * [0.85, 1, 0.72][i]) + 1);
  return (
    <Fill style={{background: '#000'}}>
      <Img src={staticFile(`tl/${i}_${String(n).padStart(2, '0')}.jpg`)} style={{position: 'absolute', inset: 0, width: 1080, height: 1350, transform: `scale(${1.03 + t * 0.0012})`, filter: 'contrast(1.04) saturate(1.06)'}} />
      <Fill style={{background: 'linear-gradient(180deg, rgba(8,14,50,.92) 10%, rgba(8,14,50,.7) 34%, transparent 54%, transparent 62%, rgba(8,14,50,.8) 82%, rgba(8,14,50,.94) 100%)'}} />
      <Fill style={{background: '#fff', opacity: mv(t, 0, 5, 0.45, 0)}} />
      <Drop at={130} size={82} top={70} color="#FFB45C">Our biggest achievement</Drop>
      <Drop at={148} size={190} top={170}>60-day job</Drop>
      <Drop at={158} size={190} top={332} fit={936}>done in 20 days</Drop>
      <Drop at={186} size={76} top={1112} light>Our 900-ton crane replaced</Drop>
      <Drop at={196} size={76} top={1204} light>a 400-ton crawler crane</Drop>
    </Fill>
  );
};

// 7. Ninety per cent, poured.
export const Tank: React.FC = () => {
  const f = useF(), p = mv(f, 4, 92, 0, 1, SOFT), dy = 730 * (1 - p), n = Math.round(90 * p), wob = Math.sin(f / 5) * (1 - p) * 3 + Math.sin(f / 9) * 1.2;
  return (
    <Fill style={{background: '#1C6FD6'}}>
      <Cam s={1.2 - 0.05 * mv(f, -10, 150, 0, 1, SOFT)} fx={413} fy={1240} dx={-200}>
        <L n="t_a.jpg" />
        <div style={{position: 'absolute', left: 0, top: 1170, width: PW, height: PH - 1170, overflow: 'hidden', opacity: p}}><Img src={x('t_b.jpg')} style={{position: 'absolute', left: 0, top: -1170}} /></div>
        <Water n={p > 0.6 ? 't_b.jpg' : 't_a.jpg'} f={f} y={1186} o={0.45} />
        {p > 0.002 && <><div style={{position: 'absolute', left: 220, top: 398 + dy, width: 386, height: 738 - dy, overflow: 'hidden'}}><Img src={x('t_liq.png')} style={{position: 'absolute', left: 0, top: -58 - dy}} /></div>
          <L n="t_top.png" px={220} py={340 + dy + wob} /></>}
        <Bloom cx={413} cy={900} r={560} o={0.28 * p} c="255,120,20" />
      </Cam>
      <Drop at={2} size={94} top={294} left={580} soft>Our cranes</Drop>
      <Drop at={10} size={94} top={396} left={580} soft>worked</Drop>
      <Drop at={14} size={260} top={500} left={574} soft>{`${String(n).padStart(2, '0')}%`}</Drop>
      <Drop at={22} size={94} top={754} left={580} soft>of the year</Drop>
    </Fill>
  );
};

// 8. The heaviest hook in the yard, the most delicate job in the world.
export const Egg: React.FC = () => {
  const f = useF(), touch = 60, a = mv(f, -13, touch, -420, 145, LAND), b = mv(f, touch + 6, 116, 145, -1130, (n) => n * n * (3 - 2 * n)), down = f >= touch, sw = down ? 0 : 0.7 * Math.sin(f / 13) * mv(f, 0, touch, 1, 0, LIN);
  return (
    <Fill style={{background: '#3F88E4'}}>
      <Cam s={mv(f, -13, touch, 1.16, 1.1, SOFT) - mv(f, touch + 6, 122, 0, 0.1, SOFT)} fx={563} fy={1240}>
        <L n="e_bg.jpg" />
        {down && <L n="e_egg.png" px={490} py={1030} />}
        <div style={{position: 'absolute', inset: 0, transformOrigin: '563px -1200px', transform: `translateY(${down ? b : a}px) rotate(${sw}deg)`}}><L n={down ? 'e_hookB.png' : 'e_hookA.png'} px={340} py={-240} /></div>
        <L n="e_cup.png" px={485} py={1110} />
      </Cam>
      <Drop at={84} size={158} top={170} center soft>0 accidents</Drop>
      <Drop at={96} size={158} top={340} center fit={960} soft>0 breakdowns</Drop>
    </Fill>
  );
};

// 9. Next year: forty-five cranes, and wind.
export const Wind: React.FC = () => {
  const f = useF(), dy = mv(f, -8, 80, 800, 0, SOFT), on = f >= 84, spin = on ? 0.021 * Math.min(f - 84, 60) ** 2 + Math.max(0, f - 144) * 2.5 : 0, off = mv(f, 84, 100, 1, 0, SOFT), w = mv(f, 84, 130, 0, 1, SOFT);
  return (
    <Fill style={{background: '#1C6FD6'}}>
      <Cam s={1.05 - 0.05 * mv(f, -13, 150, 0, 1, SOFT)} fx={407} fy={1160}>
        <L n="w_bg.jpg" /><Water n="w_bg.jpg" f={f} y={1174} o={0.45} />
        <div style={{position: 'absolute', left: 0, top: 640, width: PW, height: 528, opacity: 0.55 * w, background: 'linear-gradient(180deg, transparent, rgba(255,186,120,.85))'}} />
        <div style={{position: 'absolute', left: 0, top: 1168, width: PW, height: 234, opacity: 0.4 * w, background: 'linear-gradient(180deg, rgba(255,196,140,.8), transparent)'}} />
        <div style={{position: 'absolute', left: 0, top: 940, width: PW, height: 228, overflow: 'hidden'}}>
          <L n="w_farL.png" px={-139} py={60 + 120 * (1 - mv(f, 88, 122, 0, 1))} /><L n="w_farR.png" px={551} py={60 + 120 * (1 - mv(f, 94, 128, 0, 1))} />
        </div>
        <L n="w_crane_r.png" /><L n="w_crane.png" />
        <div style={{opacity: off}}><Rope x1={404} y1={186} x2={404} y2={300 + dy} w={2.6} /><Rope x1={410} y1={186} x2={410} y2={300 + dy} w={2.6} /></div>
        <L n="w_rotor.png" px={407 - 300} py={318 - 330 + dy} style={{transformOrigin: '300px 330px', transform: `rotate(${spin}deg)`}} />
      </Cam>
      <Drop at={40} size={330} top={70} left={640} soft>45</Drop>
      <Drop at={48} size={116} top={372} left={646} soft>cranes</Drop>
      <Drop at={54} size={116} top={490} left={646} soft>in 2027</Drop>
    </Fill>
  );
};

// 10. Their own sites, cut on the beat.
const CUT = 18, MOVE: [number, number, number][] = [[1, 0, 1], [-1, 0, 1], [0, -1, 1], [1, 0, -1], [0, 1, 1], [-1, 0, -1], [0, -1, 1]];
export const Work: React.FC = () => {
  const f = useF(), i = Math.min(6, Math.max(0, Math.floor(f / CUT))), t = f - i * CUT, [mx, my, z] = MOVE[i], q = mv(t, i ? 0 : -13, 9, 1, 0, OUT), lin = t / CUT, s = 1.1 + (z > 0 ? 0.05 * lin : 0.05 * (1 - lin)) + q * 0.16;
  return (
    <Fill style={{background: '#0b1230'}}>
      <Img src={x(`m_${i}.jpg`)} style={{position: 'absolute', inset: 0, width: 1080, height: 1350, transform: `translate(${mx * (q * 70 - 14 * lin)}px, ${my * (q * 90 - 16 * lin)}px) scale(${s})`, filter: q > 0.03 ? `blur(${q * 9}px)` : undefined}} />
      <Fill style={{background: 'linear-gradient(180deg, transparent 40%, rgba(8,14,50,.66) 66%, rgba(8,14,50,.92) 100%)'}} />
      {i > 0 && <Fill style={{background: '#fff', opacity: mv(t, 0, 4, 0.22, 0)}} />}
      <Drop at={2} size={112} top={924}>Let our 59 years</Drop>
      <Drop at={14} size={112} top={1042} fit={936}>of experience do the</Drop>
      <Drop at={34} size={112} top={1160}>heavy lifting for you</Drop>
    </Fill>
  );
};
// 11. The flagship sets the last word of the name into place, at sunrise.
export const Name: React.FC = () => {
  const f = useF(), hit = mv(f, 76, 80, 0, 1, OUT) * (1 - mv(f, 80, 124, 0, 1, OUT));
  return (
    <Fill style={{background: '#F08A3C'}}>
      <Seq n="gl" f={f} ripple={1010} />
      <Bloom cx={452} cy={595} r={560 + 200 * hit} o={0.16 + 0.03 * Math.sin(f / 15) + 0.4 * hit} c="255,176,84" />
      <Drop at={100} size={150} top={92} fit={600} soft>See you</Drop>
      <Drop at={108} size={150} top={240} fit={600} soft>in 2027</Drop>
      <Since f={f} at={86} />
    </Fill>
  );
};
// pops up under the name as it lands; lettering after the client's own ESTD 1967 mark
const Since: React.FC<{f: number; at: number}> = ({f, at}) => {
  const p = Math.max(0, f - at) / 30, k = f < at ? 0 : 1 - Math.exp(-7.5 * p) * Math.cos(11 * p), w = mv(f, at + 6, at + 26, 0, 1, OUT), line = {width: 150 * w, height: 4, borderRadius: 2, background: '#FFC36B'};
  return f < at ? null : <div style={{position: 'absolute', left: 0, right: 0, top: 1122, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 30, transform: `scale(${k})`, opacity: mv(f, at, at + 5, 0, 1, LIN), filter: 'drop-shadow(0 3px 14px rgba(20,16,70,.55))'}}>
    <div style={line} /><span style={{fontFamily: 'Since', fontStyle: 'italic', fontSize: 132, lineHeight: 1, letterSpacing: '0.02em', color: '#FFC36B', whiteSpace: 'pre', fontVariantNumeric: 'lining-nums'}}>Since 1967</span><div style={line} />
  </div>;
};
