// V3 set pieces: 2026 built and lit, the fleet revealed in the hangar, and the 7 lowered to make 2027.
import React from 'react';
import {Img} from 'remotion';
import {C, Fill, Head, INOUT, M, mv, OUT, Rise, SOFT, src, useF} from '../v2/kit';
import {random} from 'remotion';
import SHIELD from './shield.json';
import {Bloom, Flash, L, Mist, Motes, PH, PW, Sparks, Stage, strike, v3, Water} from './fx';
const lin = (n: number) => n;
const pulse = (f: number, at: number, d: number) => (f < at ? 0 : Math.exp(-(f - at) / d));

// ---------- opening, 120 frames. 0 spanner on the bolt, 30 spark bloom, pull back, 66-90 numerals strike, 90 sunrise
export const LIGHTS = [66, 74, 82, 90];
export const Intro: React.FC = () => {
  const f = useF(), wide = f >= 32, k = Math.max(0, Math.min(55, Math.round((f + 6) / 0.75)));
  const p = mv(f, 32, 78, 0, 1, OUT), s = Math.exp(Math.log(4.2) * (1 - p)) * mv(f, 60, 144, 1, 1.045, lin), sun = mv(f, 88, 106, 0, 1, SOFT);
  return (
    <Fill style={{backgroundColor: '#04102C', overflow: 'hidden'}}>
      {!wide && (
        <Stage s={mv(f, 0, 32, 1.03, 1.3, (n) => n * n * 0.6 + n * 0.4)} fx={930} fy={845}>
          <L n={`w_${String(k).padStart(2, '0')}.jpg`} />
          <Bloom x={918} y={842} r={210} o={0.35 + 0.25 * Math.sin(f * 2.1) * Math.sin(f * 0.9)} />
          <Sparks f={f + 14} x={915} y={845} a={0} b={48} rate={5} seed="c" speed={21} g={0.5} dir={-160} spread={210} life={24} w={3} />
          <Bloom x={918} y={842} r={mv(f, 20, 32, 200, 2100, (n) => n ** 3)} o={mv(f, 20, 31, 0, 1, (n) => n * n)} />
        </Stage>
      )}
      {wide && (
        <Stage s={s} fx={962} fy={400} dx={(1 - p) * -300} dy={(1 - p) * 260} blur={mv(f, 32, 52, 5, 0)}>
          <L n="o_a.jpg" />
          <Water n="o_a.jpg" f={f} y={1050} o={1 - sun} />
          {LIGHTS.map((a, i) => <L key={i} n={`o_d${i}.png`} o={strike(f - a) * (1 - sun * 0.999)} />)}
          <L n="o_b.jpg" o={sun} />
          <Water n="o_b.jpg" f={f} y={1050} o={sun} />
          {LIGHTS.map((a, i) => <Bloom key={i} x={[180, 420, 680, 970][i]} y={700} r={430} o={pulse(f, a, 7) * 0.5} />)}
          <Mist f={f} y={1000} color="rgba(255,176,96,.34)" o={0.35 + 0.5 * sun} />
          <Bloom x={34} y={858} r={mv(f, 86, 118, 120, 620, SOFT)} o={sun * 0.62} color="255,150,50" />
          <Sparks f={f} x={975} y={415} a={30} b={86} rate={2.2} seed="i" speed={7} g={0.34} dir={90} spread={200} life={34} w={1.5} />
          <Motes f={f} o={sun * 0.8} y0={420} />
          <Bloom x={965} y={430} r={mv(f, 32, 48, 620, 150)} o={mv(f, 32, 48, 1, 0, lin)} />
        </Stage>
      )}
      <Flash o={pulse(f, 90, 5) * 0.14} />
      <Fill style={{background: 'linear-gradient(180deg, rgba(2,10,38,.5) 0%, rgba(2,10,38,0) 30%)', opacity: mv(f, 78, 92, 0, 1)}} />
      <Rise at={84} dur={26} style={{left: M - 4, top: 84, whiteSpace: 'nowrap'}}><Head size={196} style={{lineHeight: 0.95}}>Aerial Infra</Head></Rise>
      <Rise at={92} style={{left: M - 1, top: 272, whiteSpace: 'nowrap'}}><Head size={104} style={{lineHeight: 0.95, letterSpacing: 0}}>The year in review</Head></Rise>
    </Fill>
  );
};

// ---------- fleet, 105 frames. Spotlights find the machines one by one, then the doors open on the sunrise
const ORDER = [0, 4, 1, 3, 2], ON = [6, 15, 22, 30, 38], LAMP = [[158, 268], [353, 248], [562, 248], [774, 248], [972, 268]], AIM = [[150, 960], [350, 965], [566, 1000], [770, 965], [980, 960]];
export const SPOTS = ON, DOORS = 47;
export const Fleet: React.FC = () => {
  const f = useF(), d = mv(f, DOORS, DOORS + 34, 0, 1, INOUT), at = (i: number) => f - ON[ORDER.indexOf(i)];
  const n = ON.filter((a) => f >= a).length, HX = 230, HY = 346, HW = 672, HH = 580, UP = 118;
  const leaf = (r: boolean) => (
    <div style={{position: 'absolute', top: 0, left: r ? HW / 2 : 0, width: HW / 2, height: HH, overflow: 'hidden', transform: `translateX(${(r ? 1 : -1) * d * HW / 2}px)`, boxShadow: '0 0 40px rgba(0,0,0,.8)', filter: `brightness(${1 - 0.45 * d})`}}>
      <Img src={v3('f_door.jpg')} style={{position: 'absolute', left: r ? -HW / 2 : 0, top: 0, width: HW, height: HH}} />
    </div>
  );
  return (
    <Fill style={{backgroundColor: '#02050D', overflow: 'hidden'}}>
      <Stage s={mv(f, -9, 74, 1.34, 1, SOFT) * mv(f, 60, 114, 1, 1.03, lin)} fx={562} fy={880} dy={UP} free>
        <L n="f_a.jpg" />
        <L n="f_b.jpg" o={d} />
        {d > 0 && d < 1 && <div style={{position: 'absolute', left: HX, top: HY, width: HW, height: HH, overflow: 'hidden'}}><L n="f_b.jpg" x={-HX} y={-HY} />{leaf(false)}{leaf(true)}</div>}
        {d < 1 && [0, 1, 2, 3, 4].map((i) => <L key={i} n={`f_m${i}.png`} o={strike(at(i))} />)}
        {d > 0 && d < 1 && <L n="f_mach.png" />}
        <Water n="f_b.jpg" f={f} y={1010} o={d * 0.8} />
        <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, mixBlendMode: 'screen', filter: 'blur(9px)', overflow: 'visible'}}>
          <defs>{LAMP.map(([x, y], i) => <linearGradient key={i} id={`b${i}`} gradientUnits="userSpaceOnUse" x1={x} y1={y} x2={AIM[i][0]} y2={AIM[i][1]}><stop offset="0" stopColor="#EAF2FF" stopOpacity=".8" /><stop offset=".45" stopColor="#A9C8FF" stopOpacity=".26" /><stop offset="1" stopColor="#7FA8F0" stopOpacity=".03" /></linearGradient>)}</defs>
          {LAMP.map(([x, y], i) => <path key={i} d={`M${x - 9},${y} L${x + 9},${y} L${AIM[i][0] + 135},${AIM[i][1]} L${AIM[i][0] - 135},${AIM[i][1]}Z`} fill={`url(#b${i})`} opacity={strike(at(i)) * (1 - 0.75 * d) + pulse(at(i), 0, 5) * 0.4} />)}
        </svg>
        {LAMP.map(([x, y], i) => <Bloom key={i} x={x} y={y} r={90} o={strike(at(i)) * 0.8 + pulse(at(i), 0, 5) * 0.2} color="150,190,255" />)}
        <Bloom x={498} y={855} r={mv(f, DOORS, DOORS + 40, 100, 640, SOFT)} o={d * 0.5} color="255,140,40" />
        <Mist f={f} y={930} color="rgba(130,170,255,.3)" o={0.6 * (1 - d)} /><Mist f={f} y={930} color="rgba(255,170,90,.3)" o={0.6 * d} />
      </Stage>
      <Fill style={{background: 'linear-gradient(180deg, #02050D 0%, #02050D 8%, rgba(2,5,13,0) 26%)'}} />
      {n > 0 && <div style={{position: 'absolute', left: M - 8, top: 78}}><Head size={330} style={{lineHeight: 0.8, transformOrigin: '0 100%', transform: `scale(${1 + 0.1 * pulse(f, ON[n - 1], 4)})`}}>{n}</Head></div>}
      <Rise at={10} style={{left: 262, top: 92}}><Head size={150} style={{lineHeight: 0.95}}>{n < 2 ? 'machine' : 'machines'}</Head></Rise>
      <Rise at={DOORS + 6} style={{left: 264, top: 236, whiteSpace: 'nowrap'}}><Head size={98} color={C.yellow} style={{lineHeight: 0.95, letterSpacing: 0}}>2 added this year</Head></Rise>
    </Fill>
  );
};

// ---------- growth, 60 frames. Five towers climb out of the ground, the last one in gold
const TOWERS = [[48, 152, 694], [190, 304, 598], [341, 472, 502], [507, 649, 403], [676, 866, 238]], UP = [0, 6, 12, 18, 25];
export const GROW = UP;
export const Growth: React.FC = () => {
  const f = useF(), G = 1026, done = UP[4] + 20, lit = mv(f, done - 4, done + 6, 0, 1);
  return (
    <Fill style={{backgroundColor: '#04102C', overflow: 'hidden'}}>
      <Stage s={mv(f, -9, done, 1.2, 1.03, SOFT) * mv(f, done, 70, 1, 1.03, lin)} fx={560} fy={960}>
        <L n="g_a.jpg" />
        <Water n="g_a.jpg" f={f} y={1030} o={1 - lit} />
        {TOWERS.map(([x0, x1, y0], i) => {
          const p = mv(f, UP[i], UP[i] + 20, 0, 1, (n) => 1 - (1 - n) ** 3), y = G - p * (G - y0), hot = i === 4;
          if (p <= 0) return null;
          return (
            <React.Fragment key={i}>
              <L n="g_b.jpg" style={{clipPath: `polygon(${x0}px ${y + 30}px, ${x1}px ${y + 30}px, ${x1}px ${G}px, ${x0}px ${G}px)`}} />
              <L n="g_b.jpg" o={p * 0.9} style={{clipPath: `inset(${G}px ${PW - x1}px 0 ${x0}px)`, WebkitMaskImage: `linear-gradient(90deg, transparent ${x0}px, #000 ${x0 + 24}px, #000 ${x1 - 24}px, transparent ${x1}px)`}} />
              <L n={`g_c${i}.png`} x={x0} y={y} />
              {p < 0.97 && <Bloom x={(x0 + x1) / 2} y={y + 18} r={hot ? 210 : 120} o={(1 - p) * 0.8 + 0.1} />}
              <Sparks f={f} x={(x0 + x1) / 2} y={y + 24} a={UP[i]} b={UP[i] + 14} rate={hot ? 4 : 2} seed={`g${i}`} speed={9} g={0.6} dir={90} spread={200} life={20} w={1.8} />
              <Bloom x={(x0 + x1) / 2} y={G} r={160} o={pulse(f, UP[i], 5) * 0.55} />
            </React.Fragment>
          );
        })}
        <L n="g_b.jpg" o={lit} />
        <Water n="g_b.jpg" f={f} y={1030} o={lit} />
        <Bloom x={770} y={600} r={620} o={pulse(f, done - 2, 9) * 0.55} />
        <Mist f={f} y={990} color="rgba(255,176,96,.32)" o={0.6} />
        <Motes f={f} o={lit * 0.8} y0={300} />
      </Stage>
      <Fill style={{background: 'linear-gradient(150deg, rgba(2,12,46,.5) 0%, rgba(2,12,46,0) 38%)'}} />
      <Rise at={2} style={{left: M - 8, top: 84}}><Head size={340} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.max(0, Math.min(8, Math.round(mv(f, 0, done, 0, 8, lin))))}%</Head></Rise>
      <Rise at={10} style={{left: M - 4, top: 344}}><Head size={136} style={{lineHeight: 0.95, letterSpacing: 0}}>growth</Head></Rise>
    </Fill>
  );
};

// ---------- hours, 75 frames. Night sweeps round the pole like a clock hand while the stars turn
export const Hours: React.FC = () => {
  const f = useF(), CX = 498.5, CY = 371, w = mv(f, 4, 40, 0, 1, INOUT), a = w * 376, night = mv(f, 36, 44, 0, 1), turn = -26 + mv(f, 0, 84, 0, 96, SOFT), done = night >= 1;
  const mask = done ? undefined : `conic-gradient(from 0deg at ${CX}px ${CY}px, #000 0deg, #000 ${Math.max(0, a - 16)}deg, transparent ${Math.max(0.01, a)}deg, transparent 360deg)`;
  const hand = (a - 8) * Math.PI / 180, hl = w > 0.005 && w < 0.96 ? Math.min(1, w * 12) * Math.min(1, (0.96 - w) * 10) : 0;
  return (
    <Fill style={{backgroundColor: '#020818', overflow: 'hidden'}}>
      <Stage s={mv(f, -9, 84, 1.13, 1.01, SOFT)} fx={560} fy={620}>
        <L n="h_a.jpg" />
        <Water n="h_a.jpg" f={f} y={1095} o={1 - night} />
        <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, WebkitMaskImage: mask, maskImage: mask}}>
          <L n="h_sky.jpg" />
          <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: 985, overflow: 'hidden', mixBlendMode: 'screen', WebkitMaskImage: 'linear-gradient(180deg, #000 78%, transparent 99%)', maskImage: 'linear-gradient(180deg, #000 78%, transparent 99%)'}}>
            <Img src={v3('h_stars.jpg')} style={{position: 'absolute', left: CX - 1000, top: CY - 1000, transform: `rotate(${turn}deg)`, filter: 'brightness(1.35) saturate(1.5)'}} />
          </div>
          <L n="h_lift.png" />
        </div>
        <Water n="h_b.jpg" f={f} y={1095} o={night} />
        {hl > 0 && <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, overflow: 'visible', mixBlendMode: 'screen', opacity: hl, filter: 'drop-shadow(0 0 14px #FFC04A)'}}>
          <defs><radialGradient id="hd" gradientUnits="userSpaceOnUse" cx={CX} cy={CY} r={1000}><stop offset="0" stopColor="#FFF3CF" /><stop offset=".6" stopColor="#FFC04A" stopOpacity=".75" /><stop offset="1" stopColor="#FFC04A" stopOpacity="0" /></radialGradient></defs>
          <line x1={CX} y1={CY} x2={CX + 1000 * Math.sin(hand)} y2={CY - 1000 * Math.cos(hand)} stroke="url(#hd)" strokeWidth={5} strokeLinecap="round" /></svg>}
        <Bloom x={CX} y={CY} r={120} o={hl * 0.8} />
        <Mist f={f} y={1050} color="rgba(255,176,96,.3)" o={0.5} />
      </Stage>
      <Fill style={{background: 'linear-gradient(0deg, rgba(2,6,20,.86) 0%, rgba(2,6,20,.55) 14%, rgba(2,6,20,0) 28%)'}} />
      <Rise at={0} style={{left: M - 8, top: 1112}}><Head size={240} style={{fontVariantNumeric: 'tabular-nums'}}>{(Math.round(mv(f, 0, 42, 0, 250, INOUT)) * 10).toLocaleString('en-IN')}+</Head></Rise>
      <Rise at={10} style={{left: 706, top: 1106, whiteSpace: 'nowrap'}}><Head size={112} style={{lineHeight: 0.9, letterSpacing: 0}}>hours<br />on site</Head></Rise>
    </Fill>
  );
};

// ---------- safety, 60 frames. 200 helmets, one for each accident-free day, build the shield as the number counts them
export const Safety: React.FC = () => {
  const f = useF(), W = SHIELD.w, K = 1.0, sw = (W / 540 / 0.62) * 1.05 * 409, sh = (sw * 474) / 409, N = SHIELD.pts.length;
  const land = (i: number) => (i === 0 ? -20 : 5 + 33 * (i / N) ** 0.62), n = SHIELD.pts.filter((_, i) => f >= land(i)).length;
  const p = mv(f, 2, 41, 0, 1, INOUT), s = Math.exp(Math.log(9.5) * (1 - p)) * mv(f, 41, 69, 1, 1.03, lin), [ax, ay] = SHIELD.pts[0], ox = 540, oy = 418;
  const cx = mv(p, 0, 1, ax, 0, lin), cy = mv(p, 0, 1, ay, 425, lin), sheen = mv(f, 38, 58, -500, 1300, SOFT);
  return (
    <Fill style={{backgroundColor: '#061A4A', overflow: 'hidden'}}>
      <Fill style={{background: 'radial-gradient(75% 62% at 50% 58%, #12408F 0%, #0A2664 48%, #051338 100%)'}} />
      <div style={{position: 'absolute', left: ox, top: oy + 425 * K, transform: `translateY(${(1 - p) * -90}px) scale(${s * K}) translate(${-cx}px, ${-cy}px)`, width: 0, height: 0}}>
        {SHIELD.pts.map(([x, y, c], i) => ({x, y, c, i})).sort((a, b) => a.y - b.y).map(({x, y, c, i}) => {
          const t = f - land(i) + 6; if (t <= 0) return null;
          const q = i === 0 ? 1 : mv(t, 0, 6, 0, 1, (n) => n * n), z = 1 + (1 - q) * 1.5 / Math.sqrt(s) - 0.1 * pulse(t, 6, 2.2), lit = Math.exp(-(((x + y * 0.5 - sheen) / 70) ** 2));
          return <Img key={i} src={v3(c ? 's_yellow.png' : 's_white.png')} style={{position: 'absolute', left: x - sw / 2, top: y - sh / 2 - (1 - q) * 40, width: sw, height: sh, opacity: Math.min(1, q * 5), transform: `scale(${z}) rotate(${(1 - q) * (random('h' + i) - 0.5) * 90}deg)`, filter: lit > 0.05 ? `brightness(${1 + 0.55 * lit})` : undefined}} />;
        })}
      </div>
      <Fill style={{background: 'linear-gradient(180deg, rgba(4,15,48,.96) 0%, rgba(4,15,48,.8) 20%, rgba(4,15,48,0) 33%)'}} />
      <div style={{position: 'absolute', left: M - 8, top: 100}}><Head size={290} style={{lineHeight: 0.8, fontVariantNumeric: 'tabular-nums'}}>{n}</Head></div>
      <Rise at={24} style={{left: 498, top: 106, whiteSpace: 'nowrap'}}><Head size={106} style={{lineHeight: 0.98, letterSpacing: 0}}>accident-free<br />days</Head></Rise>
    </Fill>
  );
};

// ---------- rating, 60 frames. Close on one dark star, then back as the row lights up bulb by bulb
const STAR_X = [152, 361, 562, 764, 966], COLS = [-60, 258, 462, 662, 864, 1190];
export const Stars: React.FC = () => {
  const f = useF(), p = mv(f, 0, 44, 0, 1, INOUT), on = (i: number) => f - 5 - i * 7, all = mv(f, 38, 46, 0, 1);
  return (
    <Fill style={{backgroundColor: '#030B20', overflow: 'hidden'}}>
      <Stage s={Math.exp(Math.log(2.5) * (1 - p)) * mv(f, 0, 69, 1.03, 1.06, lin)} fx={mv(p, 0, 1, 60, 561, lin)} fy={mv(p, 0, 1, 330, 0, lin)}>
        <L n="r_a.jpg" />
        {STAR_X.map((x, i) => {
          const m = `linear-gradient(90deg, transparent ${COLS[i] - 26}px, #000 ${COLS[i] + 26}px, #000 ${COLS[i + 1] - 26}px, transparent ${COLS[i + 1] + 26}px)`;
          return on(i) < 0 ? null : <L key={i} n="r_b.jpg" o={strike(on(i))} style={{WebkitMaskImage: m, maskImage: m}} />;
        })}
        <L n="r_b.jpg" o={all} />
        <Water n="r_a.jpg" f={f} y={1110} o={1 - all} />
        <Water n="r_b.jpg" f={f} y={1110} o={all} />
        {STAR_X.map((x, i) => <Bloom key={i} x={x} y={490} r={300} o={pulse(f, 5 + i * 7, 7) * 0.7 + (f >= 5 + i * 7 ? 0.1 + 0.05 * Math.sin(f / 5 + i) : 0)} />)}
        <Sparks f={f} x={1010} y={480} a={33} b={42} rate={8} seed="r" speed={9} g={0.4} dir={90} spread={300} life={24} w={1.8} />
        <Mist f={f} y={1075} color="rgba(255,176,96,.34)" o={0.4 + 0.3 * all} />
      </Stage>
      <Fill style={{background: 'linear-gradient(180deg, rgba(2,8,30,.6) 0%, rgba(2,8,30,0) 28%)', opacity: mv(f, 22, 36, 0, 1)}} />
      <Rise at={26} style={{left: M - 4, top: 84, whiteSpace: 'nowrap'}}><Head size={190} style={{lineHeight: 0.95}}>5-star rated</Head></Rise>
      <Rise at={33} style={{left: M - 2, top: 258, whiteSpace: 'nowrap'}}><Head size={118} color={C.yellow} style={{lineHeight: 0.95, letterSpacing: 0}}>on Justdial</Head></Rise>
    </Fill>
  );
};

// ---------- people, 75 frames. Power comes up on the stage: beams, lamps, the 5, the plus, then the man himself out of silhouette
export const People: React.FC = () => {
  const f = useF(), all = mv(f, 24, 34, 0, 1), lit = mv(f, 21, 30, 0.04, 0.93, SOFT), rim = mv(f, 6, 16, 0, 1) * (1 - 0.55 * mv(f, 22, 34, 0, 1));
  const box: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 640, display: 'block'}, mask = `url(${src('person.png')})`;
  return (
    <Fill style={{backgroundColor: '#020818', overflow: 'hidden'}}>
      <Stage s={mv(f, -9, 84, 1.16, 1.03, SOFT)} fx={300} fy={820}>
        <L n="p_0.jpg" />
        <L n="p_in.png" o={strike(f - 2)} /><L n="p_out.png" o={strike(f - 6)} /><L n="p_lamps.png" o={strike(f - 10)} />
        <L n="p_five.png" o={strike(f - 14)} /><L n="p_plus.png" o={strike(f - 19)} />
        <L n="p_1.jpg" o={all} />
        <Water n="p_1.jpg" f={f} y={960} o={all} />
        <Bloom x={230} y={780} r={360} o={pulse(f, 14, 7) * 0.6} /><Bloom x={438} y={780} r={240} o={pulse(f, 19, 7) * 0.6} />
        <Mist f={f} y={900} color="rgba(120,160,255,.26)" o={0.7} />
        <Motes f={f} o={all * 0.7} y0={300} />
      </Stage>
      <div style={{position: 'absolute', left: 490, top: 232, width: 640, height: 1200, transformOrigin: '50% 100%', transform: `scale(${mv(f, -9, 84, 0.985, 1.03, lin)})`, opacity: mv(f, -4, 6, 0, 1)}}>
        <Img src={src('person.png')} style={{...box, filter: `saturate(.7) contrast(1.06) brightness(${lit}) drop-shadow(0 0 34px rgba(255,170,70,${0.5 * rim}))`}} />
        <div style={{...box, height: 1200, mixBlendMode: 'screen', opacity: rim, WebkitMaskImage: mask, maskImage: mask, WebkitMaskSize: '640px auto', maskSize: '640px auto', WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat', background: 'linear-gradient(90deg, rgba(255,176,72,.85) 0%, rgba(255,160,60,.18) 24%, rgba(0,0,0,0) 40%, rgba(0,0,0,0) 74%, rgba(70,130,255,.7) 100%), linear-gradient(180deg, rgba(90,150,255,.55) 0%, rgba(0,0,0,0) 14%)'}} />
      </div>
      <Fill style={{background: 'linear-gradient(180deg, rgba(3,9,28,0) 62%, rgba(3,9,28,.93) 86%)'}} />
      <Rise at={24} style={{left: M, top: 922}}><Head size={136} style={{lineHeight: 0.95, letterSpacing: 0}}>years</Head></Rise>
      <Rise at={28} style={{left: M, top: 1088, whiteSpace: 'nowrap'}}><Head size={132} style={{lineHeight: 0.98, wordSpacing: '0.06em'}}>Suraj Kumar Pandey</Head></Rise>
      <Rise at={35} style={{left: M, top: 1216, whiteSpace: 'nowrap'}}><Head size={94} color={C.yellow} style={{lineHeight: 0.95, letterSpacing: 0}}>Head of Operations</Head></Rise>
    </Fill>
  );
};

// ---------- ending, 150 frames. The 7 comes down on the hook, lands at 60, everything lights, the hook leaves
export const LAND = 60;
export const End: React.FC = () => {
  const f = useF(), p = mv(f, -9, LAND, 0, 1, (n) => 1 - (1 - n) ** 2.1), ty = -262 * (1 - p), rot = -7.5 * (1 - p) ** 1.2 + 1.1 * Math.sin(f / 7) * (1 - p);
  const EX = 843, EY = 588, on = f < LAND ? 0 : mv(f, LAND, LAND + 9, 0.25, 1), hook = f < LAND + 12 ? ty : mv(f, LAND + 12, LAND + 62, 0, -213, INOUT), slings = f < LAND + 10 ? 1 : mv(f, LAND + 10, LAND + 14, 1, 0);
  const hx = 843, top = 318 + (hook + 213), z = mv(f, -9, LAND + 8, 1.72, 1, INOUT) * mv(f, LAND, 170, 1.012, 1.04, lin), shake = pulse(f, LAND, 5) * 5;
  return (
    <Fill style={{backgroundColor: '#020A22', overflow: 'hidden'}}>
      <Stage s={z} fx={mv(f, -9, LAND, 850, 700, INOUT)} fy={mv(f, -9, LAND, 600, 800, INOUT)} dx={mv(f, -9, LAND, -240, 0, INOUT)} dy={mv(f, -9, LAND, 60, 0, INOUT) + shake * Math.sin(f * 2.6)}>
        <L n="e_a.jpg" />
        <Water n="e_a.jpg" f={f} y={1100} o={1 - on} />
        <L n="e_floor.png" o={p ** 3 * 0.9 * (1 - on)} />
        <L n="e_b.jpg" o={on} />
        <Water n="e_b.jpg" f={f} y={1100} o={on} />
        <Mist f={f} y={1060} color="rgba(255,170,90,.32)" o={0.45 + 0.4 * on} />
        {/* hoist cables pay out from the jib head to the block */}
        <svg width={PW} height={PH} style={{position: 'absolute', inset: 0}} stroke="#7d7470" strokeWidth={1.5}>
          {[[833, 836.5, 136], [836.4, 839.5, 136], [846, 850, 148], [849.4, 853, 148]].map(([a, b, y], i) => <line key={i} x1={a} y1={y} x2={b} y2={top + 3} />)}
        </svg>
        <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transformOrigin: `${EX}px ${EY}px`, transform: `translateY(${ty}px) rotate(${rot}deg)`, opacity: 1 - on * (f > LAND + 8 ? 1 : 0)}}>
          <L n="e_7glow.png" x={600} y={560} style={{mixBlendMode: 'screen'}} o={0.9} />
          <L n="e_7.png" x={600} y={560} />
        </div>
        <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transformOrigin: `${EX}px ${EY}px`, transform: `translateY(${ty}px) rotate(${rot}deg)`, opacity: slings}}>
          <svg width={PW} height={PH} style={{position: 'absolute', inset: 0}} stroke="#a89787" strokeWidth={2.2} fill="none"><path d={`M${EX},${EY} L770,667 M${EX},${EY} L884,667`} /></svg>
        </div>
        <div style={{position: 'absolute', left: 800, top: 300 + (hook + 213), transformOrigin: `${hx - 800}px 78px`, transform: `rotate(${rot * 0.35}deg)`}}><Img src={v3('e_hook.png')} /></div>
        <L n="e_basket.png" x={860} y={620} o={1 - on} />
        {[165, 392, 600, 800].map((x, i) => <Bloom key={i} x={x} y={860} r={460} o={(pulse(f, LAND + i * 3, 10) + pulse(f, LAND + 90 + (3 - i) * 4, 12) * 0.35) * 0.55} />)}
        <Sparks f={f} x={752} y={1086} a={LAND} b={LAND + 5} rate={26} seed="l" speed={22} g={0.5} dir={-90} spread={190} life={34} w={2.6} />
        <Sparks f={f} x={752} y={1086} a={LAND + 5} b={LAND + 22} rate={4} seed="m" speed={13} g={0.5} dir={-90} spread={200} life={26} w={2} />
        <Motes f={f} n={70} o={on} y0={60} />
      </Stage>
      <Flash o={pulse(f, LAND, 5) * 0.16} />
      <Rise at={LAND + 8} dur={28} style={{left: M - 4, top: 92, whiteSpace: 'nowrap'}}><Head size={216} style={{lineHeight: 0.95}}>Thank you</Head></Rise>
      <Rise at={LAND + 20} dur={28} style={{left: M - 2, top: 338, whiteSpace: 'nowrap'}}><Head size={128} color={C.yellow} style={{lineHeight: 0.95, letterSpacing: 0}}>See you higher in</Head></Rise>
    </Fill>
  );
};

// ---------- logo, 120 frames. The lights of 2027 open into white and the client's own logo assembles, untouched, on it
export const Logo: React.FC = () => {
  const f = useF(), r = mv(f, -9, 22, 0, 1500, INOUT), z = mv(f, 0, 120, 0.9, 0.94, lin);
  const m = `radial-gradient(circle at 540px 800px, #000 ${Math.max(0, r - 260)}px, transparent ${r}px)`, sweep = mv(f, 2, 34, 0, 372, SOFT), sh = mv(f, 58, 86, -400, 1500, SOFT);
  const ring = `conic-gradient(from 215deg at 534px 597px, #000 ${Math.max(0, sweep - 12)}deg, transparent ${sweep}deg)`, lay: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1350};
  const wipe = mv(f, 26, 54, -10, 112, SOFT), nm = `linear-gradient(90deg, #000 ${wipe - 10}%, transparent ${wipe}%)`;
  return (
    <Fill style={{overflow: 'hidden'}}>
      <Bloom x={540} y={800} r={Math.max(1, r * 1.25)} o={mv(f, -9, 0, 0, 0.9) * mv(f, 10, 24, 1, 0)} />
      <Fill style={{background: 'radial-gradient(90% 75% at 50% 46%, #FFFFFF 0%, #FFFFFF 55%, #EEF1F7 100%)', WebkitMaskImage: f < 22 ? m : undefined, maskImage: f < 22 ? m : undefined}}>
        <div style={{...lay, transformOrigin: '540px 683px', transform: `scale(${z})`}}>
          <Img src={v3('l_ring.png')} style={{...lay, WebkitMaskImage: ring, maskImage: ring}} />
          <div style={{...lay, clipPath: 'inset(0 0 585px 0)'}}><Img src={v3('l_mark.png')} style={{...lay, transform: `translateY(${mv(f, 8, 38, 360, 0)}px)`, opacity: mv(f, 8, 14, 0, 1)}} /></div>
          <Img src={v3('l_gem.png')} style={{...lay, transformOrigin: '572px 504px', transform: `translateY(${mv(f, 28, 46, -60, 0)}px)`, opacity: mv(f, 28, 34, 0, 1)}} />
          <Img src={v3('l_name.png')} style={{...lay, WebkitMaskImage: nm, maskImage: nm}} />
          <Img src={v3('l_sub.png')} style={{...lay, transform: `translateY(${mv(f, 42, 64, 26, 0)}px)`, opacity: mv(f, 42, 56, 0, 1, lin)}} />
          <div style={{...lay, WebkitMaskImage: `url(${v3('l_name.png')})`, maskImage: `url(${v3('l_name.png')})`, background: `linear-gradient(105deg, transparent ${sh - 140}px, rgba(255,255,255,.6) ${sh}px, transparent ${sh + 140}px)`}} />
        </div>
      </Fill>
    </Fill>
  );
};
