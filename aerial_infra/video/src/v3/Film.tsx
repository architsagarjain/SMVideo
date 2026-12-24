// V3 edit: eleven scenes on the 120 bpm grid. Every cut climbs: the next scene is revealed upwards while the last one is pushed up and dims.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {INOUT, mv, Offset, Warp} from '../v2/kit';
import {Countries, Projects} from '../v2/scenes';
import {End, Fleet, Growth, Hours, Intro, Logo, People, Safety, Stars} from './scenes';
import TIMING from './timing.json';

// timing.json holds the pace of every scene; the score reads the same file. `v` slows the action, what is left of `dur` after it is reading time.
const KIND: Record<string, 'fade' | 'iris'> = {People: 'fade', End: 'fade', Logo: 'iris'}, SCENES: Record<string, React.FC> = {Intro, Growth, Fleet, Hours, Countries, Projects, Safety, Stars, People, End, Logo};
const T = TIMING.T; // half transition
let at0 = 0;
export const CUTS = TIMING.scenes.map((t) => { const a = at0; at0 += t.dur; return {S: SCENES[t.name], a, kind: KIND[t.name] ?? 'rise', t}; });
export const FILM = at0;
const warp = ({dur, orig, act, v}: (typeof TIMING.scenes)[0]) => (r: number) => r < 0 ? (r * 9) / T : r <= act * v ? r / v : act + ((r - act * v) * (orig + 9 - act)) / (dur + T - act * v);

const Shot: React.FC<{i: number; children: React.ReactNode}> = ({i, children}) => {
  const f = useCurrentFrame() + (i === 0 ? 0 : CUTS[i].a - T), a = CUTS[i].a, next = CUTS[i + 1];
  const inn = i === 0 ? 1 : mv(f, a - T, a + T, 0, 1, INOUT), out = next ? mv(f, next.a - T, next.a + T, 0, 1, INOUT) : 0;
  const rise = CUTS[i].kind === 'rise', outRise = next && next.kind === 'rise';
  return (
    <AbsoluteFill style={{clipPath: rise ? `inset(${(1 - inn) * 100}% 0 0 0)` : undefined, opacity: CUTS[i].kind === 'fade' ? inn : 1}}>
      <AbsoluteFill style={{transform: `translateY(${(rise ? (1 - inn) * 26 : 0) - (outRise ? out * 26 : 0)}%)`}}>{children}</AbsoluteFill>
      {out > 0 && next.kind !== 'iris' && <AbsoluteFill style={{background: `rgba(2,8,28,${out * 0.55})`}} />}
    </AbsoluteFill>
  );
};
export const Film: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#030B20'}}>
    {CUTS.map(({S, a, t}, i) => {
      const from = i === 0 ? 0 : a - T, end = i + 1 < CUTS.length ? CUTS[i + 1].a + (CUTS[i + 1].kind === 'iris' ? 26 : T) : FILM;
      return (
        <Sequence key={i} from={from} durationInFrames={end - from} name={t.name}>
          <Shot i={i}><Warp.Provider value={warp(t)}><Offset.Provider value={a - from}><S /></Offset.Provider></Warp.Provider></Shot>
        </Sequence>
      );
    })}
  </AbsoluteFill>
);
