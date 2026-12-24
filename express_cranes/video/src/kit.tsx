// Shared pieces: type, easing, camera, water, particles. Plates keep their own 1122x1402 geometry; Cam scales them to the frame.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
export const PW = 1122, PH = 1402, FIT = 1080 / PW, M = 72;
export const INK = '#2E3192', ORANGE = '#F26522', WHITE = '#fff';
if (typeof document !== 'undefined') {
  const h = delayRender('font');
  new FontFace('Archivo', `url(${staticFile('fonts/archivo-latin-standard-normal.woff2')})`, {weight: '100 900', stretch: '62% 125%'}).load().then((l) => { (document as any).fonts.add(l); continueRender(h); });
}
export const x = (n: string) => staticFile(`x/${n}`);
export const Off = React.createContext(0);
export const useF = () => useCurrentFrame() - React.useContext(Off);           // 0 = the cut into this scene
const cl = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
export const OUT = Easing.bezier(0.16, 1, 0.3, 1), IO = Easing.bezier(0.72, 0, 0.18, 1), SOFT = Easing.bezier(0.4, 0, 0.1, 1), LAND = Easing.bezier(0.3, 0.2, 0.1, 1), LIN = (n: number) => n;
export const mv = (f: number, a: number, b: number, from: number, to: number, e: (n: number) => number = OUT) => interpolate(f, [a, b], [from, to], {...cl, easing: e});

// Type is lowered into place on an invisible hook: each letter comes down behind a hard edge and settles.
export const Drop: React.FC<{at: number; size: number; children: string; color?: string; wdth?: number; wght?: number; step?: number; dur?: number; left?: number; right?: number; top: number; ls?: number; center?: boolean; out?: number}> =
  ({at, size, children, color = WHITE, wdth = 100, wght = 800, step = 1.6, dur = 26, left, right, top, ls = -0.025, center, out}) => {
    const f = useF(), up = out === undefined ? 0 : mv(f, out, out + 16, 0, -112, IO);
    return (
      <div style={{position: 'absolute', left: center ? 0 : left, right: center ? 0 : right, top: top - size * 0.12, overflow: 'hidden', padding: `${size * 0.12}px ${size * 0.05}px ${size * 0.12}px`, margin: `0 ${-size * 0.05}px`, textAlign: center ? 'center' : right !== undefined ? 'right' : 'left',
        fontFamily: 'Archivo', fontWeight: wght, fontStretch: `${wdth}%`, fontSize: size, lineHeight: 0.98, letterSpacing: `${ls}em`, color, whiteSpace: 'pre', fontVariantNumeric: 'tabular-nums', fontKerning: 'normal'}}>
        {children.split('').map((c, i) => <span key={i} style={{display: 'inline-block', transform: `translateY(${mv(f, at + i * step, at + i * step + dur, -128, 0, LAND) + up}%)`}}>{c === ' ' ? <span style={{display: 'inline-block', width: '0.27em'}} /> : c}</span>)}
      </div>
    );
  };

// Camera over a plate: zoom s about plate point (fx, fy), never past the plate's edge unless free
export const Cam: React.FC<{s?: number; fx?: number; fy?: number; dx?: number; dy?: number; r?: number; blur?: number; free?: boolean; children: React.ReactNode}> = ({s = 1, fx = PW / 2, fy = PH / 2, dx = 0, dy = 0, r = 0, blur = 0, free, children}) => {
  const lim = (d: number, c: number, len: number) => Math.min(c * (s - 1), Math.max((len - c) * (1 - s), d));
  if (!free) { dx = lim(dx, fx, PW); dy = lim(dy, fy, PH); }
  return <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transformOrigin: '0 0', transform: `scale(${FIT}) translate(${dx + fx}px, ${dy + fy}px) rotate(${r}deg) scale(${s}) translate(${-fx}px, ${-fy}px)`, filter: blur > 0.2 ? `blur(${blur}px)` : undefined}}>{children}</div>;
};
export const L: React.FC<{n: string; o?: number; px?: number; py?: number; style?: React.CSSProperties}> = ({n, o = 1, px = 0, py = 0, style}) => o <= 0.003 ? null : <Img src={x(n)} style={{position: 'absolute', left: px, top: py, opacity: o, maxWidth: 'none', ...style}} />;

// Living water: displaced copies of the plate seen through drifting horizontal bands
export const Water: React.FC<{n: string; f: number; y: number; o?: number; amp?: number}> = ({n, f, y, o = 0.7, amp = 4}) => (
  <>{[0, 1].map((k) => {
    const per = k ? 47 : 31, m = `repeating-linear-gradient(180deg, transparent 0px, #000 ${per * 0.35}px, #000 ${per * 0.5}px, transparent ${per * 0.85}px, transparent ${per}px)`, pos = `0 ${(k ? -1 : 1) * f * 0.8}px`;
    return <div key={k} style={{position: 'absolute', left: 0, top: y, width: PW, height: PH - y, overflow: 'hidden', opacity: o, WebkitMaskImage: m, maskImage: m, WebkitMaskPosition: pos, maskPosition: pos}}>
      <Img src={x(n)} style={{position: 'absolute', left: 0, top: -y, transform: `translate(${(k ? -1 : 1) * amp * Math.sin(f / 13 + k * 2)}px, ${(k ? 2 : -2) * Math.cos(f / 15)}px)`}} /></div>;
  })}</>
);
// Crumbs and dust shed by something heavy leaving the ground
export const Debris: React.FC<{f: number; x0: number; x1: number; y: number; floor: number; n?: number; a?: number; b?: number; color?: string}> = ({f, x0, x1, y, floor, n = 70, a = 0, b = 90, color = '#5b4a3d'}) => (
  <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
    {Array.from({length: n}, (_, i) => {
      const r = (k: string) => random(`d${i}${k}`), t = f - (a + (b - a) * r('t') ** 1.3); if (t < 0) return null;
      const px = x0 + (x1 - x0) * r('x') + (r('v') - 0.5) * t * 0.8, py = y - 30 * r('y') + 0.42 * t * t, s = 1.2 + 6 * r('s') ** 3; if (py > floor) return null;
      return <ellipse key={i} cx={px} cy={py} rx={s} ry={s * (0.8 + Math.min(1.4, t * 0.03))} fill={color} opacity={0.9} />;
    })}
  </svg>
);
export const Bloom: React.FC<{cx: number; cy: number; r: number; o: number; c?: string}> = ({cx, cy, r, o, c = '255,140,40'}) => o <= 0.004 ? null : (
  <div style={{position: 'absolute', left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, opacity: o, mixBlendMode: 'screen', background: `radial-gradient(closest-side, rgba(${c},.95) 0%, rgba(${c},.55) 30%, rgba(${c},.18) 62%, transparent 100%)`}} />
);
export const Rope: React.FC<{x1: number; y1: number; x2: number; y2: number; w?: number; c?: string}> = ({x1, y1, x2, y2, w = 2.4, c = '#20242e'}) => <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, overflow: 'visible'}}><line x1={x1} y1={y1} x2={x2} y2={y2} stroke={c} strokeWidth={w} /></svg>;
export const Fill = AbsoluteFill;
