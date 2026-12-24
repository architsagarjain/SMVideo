// V3 stage and light effects. The plates keep their own 1122x1402 geometry; Stage scales and moves the camera over them.
import React from 'react';
import {AbsoluteFill, Img, random, staticFile} from 'remotion';
export const PW = 1122, PH = 1402, FIT = 1080 / PW;
export const v3 = (n: string) => staticFile(`v3/${n}`);

// Camera: s = zoom, (fx, fy) = plate point held at screen point (sx, sy) in plate units
export const Stage: React.FC<{s?: number; fx?: number; fy?: number; dx?: number; dy?: number; blur?: number; free?: boolean; children: React.ReactNode}> = ({s = 1, fx = PW / 2, fy = PH / 2, dx = 0, dy = 0, blur = 0, free, children}) => {
  // never show past the plate's own edge (free: vertical shift is wanted)
  const lim = (d: number, c: number, len: number) => Math.min(c * (s - 1), Math.max((len - c) * (1 - s), d));
  dx = lim(dx, fx, PW); if (!free) dy = lim(dy, fy, PH);
  return (
  <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transformOrigin: '0 0', transform: `scale(${FIT}) translate(${dx}px, ${dy}px) translate(${fx}px, ${fy}px) scale(${s}) translate(${-fx}px, ${-fy}px)`, filter: blur > 0.2 ? `blur(${blur}px)` : undefined}}>{children}</div>
  );
};
export const L: React.FC<{n: string; o?: number; x?: number; y?: number; style?: React.CSSProperties}> = ({n, o = 1, x = 0, y = 0, style}) => (
  <Img src={v3(n)} style={{position: 'absolute', left: x, top: y, opacity: o, ...style}} />
);

// Wet floor: two displaced copies of the plate seen through drifting horizontal bands
export const Water: React.FC<{n: string; f: number; y: number; o?: number; amp?: number}> = ({n, f, y, o = 0.8, amp = 5}) => (
  <>{[0, 1].map((k) => {
    const per = k ? 53 : 37, m = `repeating-linear-gradient(180deg, transparent 0px, #000 ${per * 0.35}px, #000 ${per * 0.5}px, transparent ${per * 0.85}px, transparent ${per}px)`, pos = `0 ${(k ? -1 : 1) * f * 1.1}px`;
    return (
      <div key={k} style={{position: 'absolute', left: 0, top: y, width: PW, height: PH - y, overflow: 'hidden', opacity: o, WebkitMaskImage: m, maskImage: m, WebkitMaskPosition: pos, maskPosition: pos}}>
        <Img src={v3(n)} style={{position: 'absolute', left: 0, top: -y, transform: `translate(${(k ? -1 : 1) * amp * Math.sin(f / 9 + k * 2)}px, ${(k ? 3 : -3) * Math.cos(f / 11)}px)`}} />
      </div>
    );
  })}</>
);
export const Mist: React.FC<{f: number; y: number; color: string; o?: number}> = ({f, y, color, o = 0.5}) => (
  <div style={{position: 'absolute', left: 0, top: y - 130, width: PW, height: 260, overflow: 'hidden', mixBlendMode: 'screen', opacity: o}}>
    {[0, 1, 2, 3, 4].map((i) => <div key={i} style={{position: 'absolute', left: -300 + i * 270 + (i % 2 ? -1 : 1) * f * (0.8 + i * 0.12), top: 40 + (i % 3) * 22, width: 620, height: 170, background: `radial-gradient(closest-side, ${color}, transparent)`}} />)}
  </div>
);

// Hot metal sparks: ballistic streaks from one point. rate = sparks per frame between a and b
export const Sparks: React.FC<{f: number; x: number; y: number; a: number; b: number; rate: number; seed: string; speed?: number; g?: number; dir?: number; spread?: number; life?: number; w?: number}> =
  ({f, x, y, a, b, rate, seed, speed = 14, g = 0.55, dir = -90, spread = 360, life = 26, w = 2.4}) => {
    const out: React.ReactNode[] = [];
    for (let i = 0; i < (b - a) * rate; i++) {
      const r = (k: string) => random(`${seed}${i}${k}`), t = f - a - i / rate, T = life * (0.4 + 0.6 * r('l'));
      if (t < 0 || t > T) continue;
      const th = ((dir + (r('d') - 0.5) * spread) * Math.PI) / 180, v = speed * (0.25 + 0.95 * r('v') ** 1.5), drag = 0.94, kx = (1 - drag ** t) / (1 - drag);
      const vx = Math.cos(th) * v, vy = Math.sin(th) * v, px = x + vx * kx, py = y + vy * kx + 0.5 * g * t * t, q = 1.6, ux = vx * drag ** t, uy = vy * drag ** t + g * t, fade = 1 - (t / T) ** 2;
      out.push(<line key={i} x1={px} y1={py} x2={px - ux * q} y2={py - uy * q} stroke={t / T < 0.3 ? '#FFF6D8' : t / T < 0.65 ? '#FFD071' : '#FF9A33'} strokeWidth={w * (0.5 + r('w'))} opacity={fade} />);
    }
    return <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, overflow: 'visible', mixBlendMode: 'screen', filter: 'drop-shadow(0 0 5px #FF9A2E)'}} strokeLinecap="round">{out}</svg>;
  };
// Slow golden dust rising through the frame
export const Motes: React.FC<{f: number; n?: number; o?: number; y0?: number; y1?: number}> = ({f, n = 46, o = 1, y0 = 200, y1 = 1250}) => (
  <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, opacity: o, mixBlendMode: 'screen'}}>
    {Array.from({length: n}, (_, i) => {
      const r = (k: string) => random(`m${i}${k}`), h = y1 - y0, y = y1 - ((r('y') * h + f * (1.2 + 2.6 * r('s'))) % h), x = r('x') * PW + 24 * Math.sin(f / 28 + 6 * r('p')), k = Math.sin((Math.PI * (y1 - y)) / h);
      return <circle key={i} cx={x} cy={y} r={1 + 2.3 * r('r') ** 2} fill="#FFC45C" opacity={k * (0.35 + 0.65 * Math.abs(Math.sin(f / (8 + 10 * r('b')) + 6 * r('q'))))} />;
    })}
  </svg>
);
export const Bloom: React.FC<{x: number; y: number; r: number; o: number; color?: string}> = ({x, y, r, o, color = '255,160,56'}) => o <= 0.004 ? null : (
  <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, opacity: o, mixBlendMode: 'screen', background: `radial-gradient(closest-side, rgba(255,236,196,1) 0%, rgba(${color},.7) 14%, rgba(${color},.2) 48%, transparent 100%)`}} />
);
export const Flash: React.FC<{o: number; c?: string}> = ({o, c = '#FF9A2E'}) => o <= 0.004 ? null : <AbsoluteFill style={{background: c, opacity: o, mixBlendMode: 'screen'}} />;
// A tube striking: two quick stutters, then on
export const strike = (t: number) => t < 0 ? 0 : t < 1 ? 0.75 : t < 2 ? 0.2 : t < 3 ? 0.9 : t < 4 ? 0.45 : 1;
