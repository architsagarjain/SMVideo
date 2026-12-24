// V3 edit: ten scenes on the 120 bpm grid. Every cut climbs: the next scene is revealed upwards while the last one is pushed up and dims.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {INOUT, mv, Offset} from '../v2/kit';
import {Countries, Projects} from '../v2/scenes';
import {End, Fleet, Growth, Hours, Intro, People, Safety, Stars} from './scenes';

export const FILM = 900;
export const CUTS: [React.FC, number, 'rise' | 'fade'][] = [
  [Intro, 0, 'rise'], [Growth, 120, 'rise'], [Fleet, 180, 'rise'], [Hours, 285, 'rise'], [Countries, 360, 'rise'],
  [Projects, 465, 'rise'], [Safety, 555, 'rise'], [Stars, 615, 'rise'], [People, 675, 'fade'], [End, 750, 'fade'],
];
const T = 9; // half transition

const Shot: React.FC<{i: number; children: React.ReactNode}> = ({i, children}) => {
  const f = useCurrentFrame() + (i === 0 ? 0 : CUTS[i][1] - T), a = CUTS[i][1], next = CUTS[i + 1];
  const inn = i === 0 ? 1 : mv(f, a - T, a + T, 0, 1, INOUT), out = next ? mv(f, next[1] - T, next[1] + T, 0, 1, INOUT) : 0;
  const rise = CUTS[i][2] === 'rise', outRise = next && next[2] === 'rise';
  return (
    <AbsoluteFill style={{clipPath: rise ? `inset(${(1 - inn) * 100}% 0 0 0)` : undefined, opacity: rise ? 1 : inn}}>
      <AbsoluteFill style={{transform: `translateY(${(rise ? (1 - inn) * 26 : 0) - (outRise ? out * 26 : 0)}%)`}}>{children}</AbsoluteFill>
      {out > 0 && <AbsoluteFill style={{background: `rgba(2,8,28,${out * 0.55})`}} />}
    </AbsoluteFill>
  );
};
export const Film: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#030B20'}}>
    {CUTS.map(([S, a], i) => {
      const from = i === 0 ? 0 : a - T, end = i + 1 < CUTS.length ? CUTS[i + 1][1] + T : FILM;
      return (
        <Sequence key={i} from={from} durationInFrames={end - from} name={S.name}>
          <Shot i={i}><Offset.Provider value={a - from}><S /></Offset.Provider></Shot>
        </Sequence>
      );
    })}
  </AbsoluteFill>
);
