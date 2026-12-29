// Everything after 26 s of the 41.6 s cut, re-timed: every cut sits on a beat of the score (tools/music.py, CUT=2) and moves the same way. Frame 0 here is frame 760 of the film.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {Bloom, Drop, Fill, IO, LIN, mv, Off, OUT, Seq, useFont} from './kit';
export const bt = (k: number) => Math.round((k * 1247) / 69);
const G = 760, WIN = bt(43), WORK = bt(55), NAME = bt(63), CARD = bt(73) - 32, H = 7, full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1350};
export const TAIL = CARD + 117 - G;
const pad = (n: number) => String(n).padStart(3, '0'), src = (p: string, n: number, last: number) => staticFile(`tail/${p}_${pad(Math.max(0, Math.min(last, n)))}.jpg`);
// One move for every cut: the old picture is pushed out by the new one, blurred by its own speed
const Push: React.FC<{f: number; a?: number; b?: number; ia?: 'x' | 'y'; ib?: 'x' | 'y'; children: React.ReactNode}> = ({f, a, b, ia = 'x', ib = 'x', children}) => {
  const P = (c: number | undefined, g: number, d: number) => c === undefined ? d : mv(g, c - H, c + H, 0, 1, IO); if ((a !== undefined && f <= a - H) || (b !== undefined && f >= b + H)) return null;
  const p = P(a, f, 1), q = P(b, f, 0), vp = P(a, f + 0.5, 1) - P(a, f - 0.5, 1), vq = P(b, f + 0.5, 0) - P(b, f - 0.5, 0), X = ((ia === 'x' ? 1 - p : 0) - (ib === 'x' ? q : 0)) * 1080, Y = ((ia === 'y' ? 1 - p : 0) - (ib === 'y' ? q : 0)) * 1350;
  const bx = ((ia === 'x' ? vp : 0) + (ib === 'x' ? vq : 0)) * 1080 * 0.24, by = ((ia === 'y' ? vp : 0) + (ib === 'y' ? vq : 0)) * 1350 * 0.24, blur = bx + by > 1.2, id = `t${a ?? 0}_${b ?? 0}`;
  return <div style={{...full, overflow: 'hidden', transform: `translate(${X}px, ${Y}px)`, filter: blur ? `url(#${id})` : undefined}}>
    {blur && <svg width={0} height={0} style={{position: 'absolute'}}><filter id={id} x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB"><feGaussianBlur stdDeviation={`${bx} ${by}`} edgeMode="duplicate" /></filter></svg>}{children}</div>;
};
const Win: React.FC<{f: number}> = ({f}) => (
  <Fill style={{background: '#0b1230'}}>
    {[0, 1, 2].map((i) => { const a = bt(43 + 4 * i), t = f - a; return (
      <Push key={i} f={f} a={i ? a : undefined} b={i < 2 ? bt(47 + 4 * i) : undefined}><Img src={src(`r${i}`, t + H, 89)} style={{...full, transform: `scale(${1.03 + (t + H) * 0.0007})`, filter: 'contrast(1.05) saturate(1.1) brightness(1.06)'}} /></Push>); })}
    <Fill style={{background: 'linear-gradient(180deg, rgba(8,14,50,.92) 6%, rgba(8,14,50,.72) 32%, transparent 52%)'}} />
    <Fill style={{opacity: mv(f, bt(47) - H, bt(47) + H, 0, 1, LIN), background: 'linear-gradient(180deg, transparent 64%, rgba(8,14,50,.8) 82%, rgba(8,14,50,.94) 100%)'}} />
    <Off.Provider value={WIN - G}>
      <Drop at={3} size={82} top={70} color="#FFB45C">Our biggest achievement</Drop>
      <Drop at={10} size={190} top={170}>60-day job</Drop>
      <Drop at={18} size={190} top={332} fit={936}>done in 20 days</Drop>
      <Drop at={76} size={76} top={1112} light step={3}>Our 900-ton crane replaced</Drop>
      <Drop at={84} size={76} top={1204} light step={3}>a 400-ton crawler crane</Drop>
    </Off.Provider>
  </Fill>
);
const Work: React.FC<{f: number}> = ({f}) => (
  <Fill style={{background: '#0b1230'}}>
    {[1, 3, 4, 6].map((n, i) => { const a = bt(55 + 2 * i), t = (f - a + H) / 50; return (
      <Push key={n} f={f} a={i ? a : undefined} b={i < 3 ? bt(57 + 2 * i) : undefined}><Img src={staticFile(`w5/m_${n}.jpg`)} style={{...full, transform: `scale(${i % 2 ? 1.12 - 0.06 * t : 1.05 + 0.06 * t})`}} /></Push>); })}
    <Fill style={{background: 'linear-gradient(180deg, transparent 46%, rgba(8,14,50,.58) 68%, rgba(8,14,50,.9) 100%)'}} />
    <Off.Provider value={WORK - G}>
      <Drop at={2} size={112} top={924} step={3}>Let our 59 years</Drop>
      <Drop at={9} size={112} top={1042} fit={936} step={3}>of experience do the</Drop>
      <Drop at={17} size={112} top={1160} step={3}>heavy lifting for you</Drop>
    </Off.Provider>
  </Fill>
);
const Name: React.FC<{f: number}> = ({f}) => { const t = f - NAME + 6, hit = mv(t, 76, 80, 0, 1, OUT) * (1 - mv(t, 80, 124, 0, 1, OUT)); return (
  <Fill style={{background: '#F08A3C', transform: `scale(${1.01 + 0.10 * (1 - mv(f, NAME, NAME + 34, 0, 1)) + 0.0001 * (f - NAME)})`}}>
    <Seq n="gl5" f={t} ripple={1010} /><Bloom cx={452} cy={595} r={560 + 200 * hit} o={0.16 + 0.03 * Math.sin(t / 15) + 0.4 * hit} c="255,176,84" />
  </Fill>); };
export const Tail: React.FC = () => {
  const f = useCurrentFrame() + G; if (!useFont()) return null;
  const veil = mv(f, NAME - 9, NAME, 0, 1, (n) => n * n) - mv(f, NAME, NAME + 26, 0, 1, (n) => 1 - (1 - n) ** 2), night = mv(f, CARD - 18, CARD + 4, 0, 1, LIN), card = mv(f, CARD - 9, CARD + 9, 0, 1, (n) => n * n * (3 - 2 * n));
  return <AbsoluteFill style={{background: '#0b1230', overflow: 'hidden'}}>
    <Push f={f} b={WIN} ib="y"><Img src={src('l', f - G, 19)} style={full} /></Push>
    {f < WORK + H && <Push f={f} a={WIN} ia="y" b={WORK}><Win f={f} /></Push>}
    {f < NAME && <Push f={f} a={WORK}><Work f={f} /></Push>}
    {f >= NAME && f < CARD + 9 && <><Name f={f} /><Fill style={{opacity: night, background: '#1a2766', mixBlendMode: 'multiply'}} /></>}
    {veil > 0.003 && <Fill style={{opacity: veil, background: 'radial-gradient(circle at 42% 45%, #fff 0%, #FFF3D6 40%, #FFC27A 100%)'}} />}
    {card > 0 && <Img src={src('c', f - CARD, 111)} style={{...full, opacity: card}} />}
  </AbsoluteFill>;
};
