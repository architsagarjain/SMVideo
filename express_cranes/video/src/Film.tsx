// The Impossible Lift: eleven scenes on a 100 bpm grid. Every cut is a crane move: the camera cranes up, down or swings across with real motion blur.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {FIT, IO, mv, Off} from './kit';
import * as S from './scenes';
import TIMING from './timing.json';
type Kind = 'up' | 'down' | 'left' | 'fade' | 'iris';
const T = TIMING.T; let acc = 0;
export const CUTS = TIMING.scenes.map((t) => { const a = acc; acc += t.dur; return {C: (S as any)[t.name] as React.FC, a, kind: ((t as any).in ?? 'fade') as Kind, name: t.name}; });
export const FILM = acc;
const dir = (k: Kind): [number, number] => k === 'up' ? [0, -1] : k === 'down' ? [0, 1] : k === 'left' ? [1, 0] : [0, 0];
const Shot: React.FC<{i: number; from: number; children: React.ReactNode}> = ({i, from, children}) => {
  const f = useCurrentFrame() + from, a = CUTS[i].a, nx = CUTS[i + 1], k = CUTS[i].kind, [ix, iy] = dir(k), [ox, oy] = nx ? dir(nx.kind) : [0, 0];
  const P = (c: number, g: number) => mv(g, c - T, c + T, 0, 1, IO), inn = i ? P(a, f) : 1, out = nx ? P(nx.a, f) : 0;
  const vi = i ? P(a, f + 0.5) - P(a, f - 0.5) : 0, vo = nx ? P(nx.a, f + 0.5) - P(nx.a, f - 0.5) : 0, push = ix || iy, pushO = ox || oy;
  const bx = Math.abs(ix) * vi * 1080 * 0.26 + Math.abs(ox) * vo * 1080 * 0.26, by = Math.abs(iy) * vi * 1350 * 0.26 + Math.abs(oy) * vo * 1350 * 0.26, blur = bx + by > 1.2;
  const tx = (ix * (1 - inn) - ox * out) * 100, ty = (iy * (1 - inn) - oy * out) * 100, id = `mb${i}`;
  const iris = k === 'iris' && i ? mv(f, a - T, a + T + 6, 0, 1500, IO) : 0;
  return (
    <AbsoluteFill style={{overflow: 'hidden', opacity: k === 'fade' && i ? inn : 1, transform: push || pushO ? `translate(${tx}%, ${ty}%)` : undefined, clipPath: k === 'iris' ? `circle(${iris}px at ${563 * FIT}px ${599 * FIT}px)` : undefined, filter: blur ? `url(#${id})` : undefined}}>
      {blur && <svg width={0} height={0} style={{position: 'absolute'}}><filter id={id} x="-5%" y="-5%" width="110%" height="110%" colorInterpolationFilters="sRGB"><feGaussianBlur stdDeviation={`${bx} ${by}`} edgeMode="duplicate" /></filter></svg>}
      {children}
    </AbsoluteFill>
  );
};
export const Film: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#0A2A6B'}}>
    {CUTS.map(({C, a, name}, i) => {
      const from = i ? a - T : 0, end = i + 1 < CUTS.length ? CUTS[i + 1].a + T + (CUTS[i + 1].kind === 'iris' ? 8 : 0) : FILM;
      return <Sequence key={name} from={from} durationInFrames={end - from} name={name}><Shot i={i} from={from}><Off.Provider value={a - from}><C /></Off.Provider></Shot></Sequence>;
    })}
  </AbsoluteFill>
);
