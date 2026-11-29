import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ANTON} from '../series/kit2';
import {GROT} from '../ads/extras';
import {RANKS} from './config';

/** Static mock-ups of three ranking-board styles (red → yellow → green), for picking one. */
const INK = '#141414';
const COCOA = '#3B2418';
// green (best) -> yellow -> red, sampled per rank
const RAMP = ['#2E9E5B', '#4FAE4E', '#7DBB42', '#A8C23A', '#D1C13A', '#E8B23A', '#EE9A3A', '#EC7F3B', '#E4623D', '#D9483F'];
const col = (r: number) => RAMP[r - 1];
const tier = (r: number) => (r <= 3 ? {name: 'BEST PICKS', c: '#2E9E5B', bg: '#EAF6EE'} : r <= 7 ? {name: 'GOOD', c: '#D39A12', bg: '#FCF5E3'} : {name: 'OKAY', c: '#D9483F', bg: '#FCECEA'});

const Pack: React.FC<{img?: string; size: number}> = ({img, size}) => (
  <div style={{width: size, height: size, borderRadius: 14, background: '#F3EEE6', padding: 5, boxSizing: 'border-box', flexShrink: 0}}>
    {img ? <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'contain'}} /> : null}
  </div>
);
const Header: React.FC<{dark?: boolean}> = ({dark}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: 140, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12}}>
    <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 24, letterSpacing: 7, color: dark ? 'rgba(255,255,255,0.55)' : '#8A7A6A'}}>BHAVIKA&apos;S RANKING</span>
    <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
      <span style={{fontFamily: ANTON, fontSize: 116, lineHeight: 0.9, color: dark ? '#FFFFFF' : INK}}>TOP 10</span>
      <div style={{width: 3, height: 84, background: dark ? '#FFFFFF' : COCOA, opacity: 0.25}} />
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 38, lineHeight: 1.05, color: dark ? '#F3E6D8' : COCOA}}>Dark chocolates<br />in India</span>
    </div>
  </div>
);
const Brand: React.FC<{r: (typeof RANKS)[number]; color?: string}> = ({r, color = INK}) => (
  <div style={{flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', gap: 6}}>
    <span style={{fontFamily: GROT, fontWeight: 800, fontSize: r.brand.length > 15 ? 40 : 44, lineHeight: 1, color, whiteSpace: 'nowrap'}}>{r.brand}</span>
    {r.pct ? <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 24, color: color === INK ? '#7A6F63' : 'rgba(255,255,255,0.8)'}}>{`${r.pct} cacao`}</span> : null}
  </div>
);
const sorted = [...RANKS].sort((a, b) => a.r - b.r);

/** A: three tiers - BEST PICKS (green), GOOD (yellow), OKAY (red) - tinted rows, coloured rank numbers. */
const VariantA: React.FC = () => {
  let y = 360;
  const out: React.ReactNode[] = [];
  let last = '';
  for (const r of sorted) {
    const tr = tier(r.r);
    if (tr.name !== last) {
      out.push(
        <div key={tr.name} style={{position: 'absolute', left: 60, top: y, display: 'flex', alignItems: 'center', gap: 12}}>
          <div style={{width: 14, height: 14, borderRadius: '50%', background: tr.c}} />
          <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 24, letterSpacing: 4, color: tr.c}}>{tr.name}</span>
        </div>,
      );
      y += 44;
      last = tr.name;
    }
    out.push(
      <div key={r.r} style={{position: 'absolute', left: 50, right: 50, top: y, height: 112, borderRadius: 22, background: tr.bg, display: 'flex', alignItems: 'center', gap: 20, padding: '0 22px', boxShadow: r.r === 4 ? `0 0 0 4px ${tr.c}` : 'none'}}>
        <span style={{width: 64, fontFamily: ANTON, fontSize: 60, color: tr.c, textAlign: 'center'}}>{r.r}</span>
        <Pack img={r.img} size={92} />
        <Brand r={r} />
      </div>,
    );
    y += 122;
  }
  return (
    <AbsoluteFill style={{background: '#FBF8F3'}}>
      <Header />
      {out}
    </AbsoluteFill>
  );
};

/** B: minimal white rows with a green -> red colour spine on the left; each rank's circle takes its colour. */
const VariantB: React.FC = () => (
  <AbsoluteFill style={{background: '#FBF8F3'}}>
    <Header />
    <div style={{position: 'absolute', left: 92, top: 400, width: 10, height: 1340, borderRadius: 5, background: `linear-gradient(180deg, ${RAMP[0]}, ${RAMP[4]}, ${RAMP[9]})`, opacity: 0.35}} />
    {sorted.map((r, i) => (
      <div key={r.r} style={{position: 'absolute', left: 50, right: 50, top: 372 + i * 138, height: 126, display: 'flex', alignItems: 'center', gap: 22}}>
        <div style={{width: 94, height: 94, borderRadius: '50%', background: col(r.r), display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 8px 18px -8px rgba(0,0,0,0.45)', flexShrink: 0}}>
          <span style={{fontFamily: ANTON, fontSize: 50, color: '#FFFFFF'}}>{r.r}</span>
        </div>
        <div style={{flex: 1, height: 116, borderRadius: 22, background: '#FFFFFF', boxShadow: r.r === 4 ? `0 0 0 4px ${col(r.r)}, 0 14px 30px -14px rgba(0,0,0,0.35)` : '0 10px 24px -16px rgba(0,0,0,0.35)', display: 'flex', alignItems: 'center', gap: 20, padding: '0 20px'}}>
          <Pack img={r.img} size={96} />
          <Brand r={r} />
          {r.pct ? <div style={{width: 120, height: 10, borderRadius: 5, background: '#EFE8DD', overflow: 'hidden'}}><div style={{width: `${parseInt(r.pct, 10)}%`, height: '100%', background: col(r.r)}} /></div> : null}
        </div>
      </div>
    ))}
  </AbsoluteFill>
);

/** C: heat-scale rows - each row filled with its colour (green at the top, red at the bottom), white text. */
const VariantC: React.FC = () => (
  <AbsoluteFill style={{background: '#17110D'}}>
    <Header dark />
    {sorted.map((r, i) => (
      <div key={r.r} style={{position: 'absolute', left: 50, right: 50, top: 372 + i * 138, height: 124, borderRadius: 24, background: `linear-gradient(90deg, ${col(r.r)}, ${col(r.r)}DD)`, display: 'flex', alignItems: 'center', gap: 22, padding: '0 22px', boxShadow: r.r === 4 ? '0 0 0 4px #FFFFFF' : '0 12px 26px -14px rgba(0,0,0,0.6)'}}>
        <span style={{width: 70, fontFamily: ANTON, fontSize: 64, color: '#FFFFFF', textAlign: 'center'}}>{r.r}</span>
        <Pack img={r.img} size={96} />
        <Brand r={r} color="#FFFFFF" />
      </div>
    ))}
  </AbsoluteFill>
);

export const BoardMock: React.FC<{v: string}> = ({v}) => (v === 'A' ? <VariantA /> : v === 'B' ? <VariantB /> : <VariantC />);
