// The Impossible Lift: eleven scenes on a 100 bpm grid. Cuts change with the picture: crane up or down, swing across, fly through, drop out of cloud, or cut on the flash of the sun.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {IO, LIN, mv, Off, useFont} from './kit';
import * as S from './scenes';
import TIMING from './timing.json';
type Kind = 'up' | 'down' | 'left' | 'fade' | 'zoom' | 'cloud' | 'sun';
const T = TIMING.T; let acc = 0;
export const CUTS = TIMING.scenes.map((t) => { const a = acc; acc += t.dur; return {C: (S as any)[t.name] as React.FC, a, kind: ((t as any).in ?? 'fade') as Kind, name: t.name}; });
export const FILM = acc;
const dir = (k: Kind): [number, number] => k === 'up' ? [0, -1] : k === 'down' ? [0, 1] : k === 'left' ? [1, 0] : [0, 0];
const Shot: React.FC<{i: number; from: number; children: React.ReactNode}> = ({i, from, children}) => {
  const f = useCurrentFrame() + from, a = CUTS[i].a, nx = CUTS[i + 1], k = CUTS[i].kind, ok = nx?.kind, [ix, iy] = dir(k), [ox, oy] = nx ? dir(nx.kind) : [0, 0], dur = (nx ? nx.a : FILM) - a;
  const P = (c: number, g: number) => mv(g, c - T, c + T, 0, 1, IO), inn = i ? P(a, f) : 1, out = nx ? P(nx.a, f) : 0;
  const vi = i ? P(a, f + 0.5) - P(a, f - 0.5) : 0, vo = nx ? P(nx.a, f + 0.5) - P(nx.a, f - 0.5) : 0, zi = i && k === 'zoom', zo = ok === 'zoom', cut = i && (k === 'cloud' || k === 'sun');
  const bx = (Math.abs(ix) * vi + Math.abs(ox) * vo) * 1080 * 0.26 + (zi ? vi * 90 : 0) + (zo ? vo * 90 : 0), by = (Math.abs(iy) * vi + Math.abs(oy) * vo) * 1350 * 0.26 + (zi ? vi * 90 : 0) + (zo ? vo * 90 : 0), blur = bx + by > 1.2;
  const tx = (ix * (1 - inn) - ox * out) * 100, ty = (iy * (1 - inn) - oy * out) * 100, id = `mb${i}`;
  const s = (1 + 0.03 * mv(f, a, a + dur, 0, 1, LIN)) * (zi ? 1.4 - 0.4 * inn : 1) * (zo ? 1 + 1.5 * out ** 1.6 : 1) * (cut ? 1 + 0.12 * (1 - mv(f, a, a + 34, 0, 1, (n) => 1 - (1 - n) ** 3)) : 1) * (ok === 'cloud' ? 1 + 0.25 * mv(f, nx.a - T, nx.a, 0, 1, (n) => n * n) : 1);
  if (cut && f < a) return null; if (nx && (ok === 'cloud' || ok === 'sun') && f >= nx.a) return null;
  return (
    <AbsoluteFill style={{overflow: 'hidden', opacity: zi ? mv(f, a - 7, a + 5, 0, 1, LIN) : k === 'fade' && i ? inn : 1, transform: `translate(${tx}%, ${ty}%) scale(${s})`, filter: blur ? `url(#${id})` : undefined}}>
      {blur && <svg width={0} height={0} style={{position: 'absolute'}}><filter id={id} x="-5%" y="-5%" width="110%" height="110%" colorInterpolationFilters="sRGB"><feGaussianBlur stdDeviation={`${bx} ${by}`} edgeMode="duplicate" /></filter></svg>}
      {children}
    </AbsoluteFill>
  );
};
const Veil: React.FC = () => { const f = useCurrentFrame(); return <>{CUTS.map(({a, kind}, i) => {
  if (!i || (kind !== 'cloud' && kind !== 'sun') || f < a - T || f > a + 26) return null; const o = kind === 'cloud' ? mv(f, a - T, a - 1, 0, 1, (n) => n ** 1.6) - mv(f, a, a + 20, 0, 1, LIN) : mv(f, a - 5, a, 0, 1, (n) => n * n) - mv(f, a, a + 24, 0, 1, (n) => 1 - (1 - n) ** 2);
  return <AbsoluteFill key={i} style={{background: kind === 'cloud' ? '#F4F8FF' : 'radial-gradient(circle at 42% 45%, #fff 0%, #FFF3D6 40%, #FFC27A 100%)', opacity: o}} />; })}</>; };
export const Film: React.FC = () => !useFont() ? null : (
  <AbsoluteFill style={{backgroundColor: '#0A2A6B'}}>
    {CUTS.map(({C, a, name}, i) => {
      const from = i ? a - T : 0, end = i + 1 < CUTS.length ? CUTS[i + 1].a + T : FILM;
      return <Sequence key={name} from={from} durationInFrames={end - from} name={name}><Shot i={i} from={from}><Off.Provider value={a - from}><C /></Off.Provider></Shot></Sequence>;
    })}
    <Veil />
  </AbsoluteFill>
);
