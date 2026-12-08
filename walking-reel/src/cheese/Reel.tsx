import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {EASE_IN, EASE_OUT, SERIF, lerp, tween} from '../theme';
import {ANTON, popAt} from '../series/kit2';
import {GROT} from '../ads/extras';
import captions from './captions.json';
import timemap from './timemap.json';

/**
 * Cheese ranking reel (9:16, ~64 s, no music). Minimal: her talking head, the pack of each cheese on a clean
 * card above her head with its score, subtitles on her chest, punch-in zooms on the scores, a mystery card for
 * the 10/10 winner (she reveals it in DMs).
 */
export const CHEESE_FRAMES = (timemap as {frames: number}).frames;
const FPS = 30;
const W = '#FFFFFF';
const INK = '#141414';
const CHEESE = '#FFC72C';
const clamp = (x: number) => Math.max(0, Math.min(1, x));

type Rank = {name: string; img?: string; start: number; end: number; score: string; at: number; n: number};
const RANKS: Rank[] = [
  {n: 1, name: 'Britannia', img: 'cheese/packs/britannia_c.png', start: 2.47, end: 9.03, score: '3', at: 3.77},
  {n: 2, name: 'Milky Mist', img: 'cheese/packs/milkymist.png', start: 9.03, end: 16.23, score: '5', at: 9.91},
  {n: 3, name: 'Amul Processed', img: 'cheese/packs/amul_processed.png', start: 16.23, end: 23.5, score: '6', at: 17.51},
  {n: 4, name: 'Go', img: 'cheese/packs/go.png', start: 23.5, end: 31.0, score: '6.5', at: 24.3},
  {n: 5, name: 'Amul A+', img: 'cheese/packs/amul_aplus.png', start: 31.0, end: 39.53, score: '7', at: 32.02},
  {n: 6, name: 'Heritage', img: 'cheese/packs/heritage.png', start: 39.53, end: 46.23, score: '7.5', at: 40.29},
  {n: 7, name: "D'lecta", img: 'cheese/packs/dlecta.png', start: 46.23, end: 51.27, score: '8', at: 47.35},
  {n: 8, name: '?', start: 51.27, end: 99, score: '10', at: 51.91},
];
const WINNER_AT = 58.61;
const HOOK_END = 2.47;
const colorOf = (s: number) => (s >= 9 ? '#2E9E5B' : s >= 7.5 ? '#5DB548' : s >= 7 ? '#A8C23A' : s >= 6 ? '#E8B23A' : s >= 5 ? '#EE8A3A' : '#E0483F');

// punch-in zooms (hard cut in, hard cut out)
const PUNCH = [
  {a: 1.62, b: 2.47, s: 1.1},
  ...RANKS.map((r) => ({a: r.at, b: r.at + 1.05, s: 1.07})),
  {a: WINNER_AT, b: 59.2, s: 1.1},
  {a: 61.33, b: 62.99, s: 1.06},
];
const zoomAt = (t: number) => PUNCH.find((p) => t >= p.a && t < p.b)?.s ?? 1;

const Her: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{scale: `${zoomAt(t)}`, transformOrigin: '540px 1030px'}}>
    <OffthreadVideo src={staticFile('cheese/footage_1080.mp4')} muted style={{width: 1080, height: 1920}} />
  </AbsoluteFill>
);

// ------------------------------------------------------------------------------------------------
// Hook: the seven packs fan out above her head, then "wrong" shakes them.
// ------------------------------------------------------------------------------------------------
const Fan: React.FC<{t: number}> = ({t}) => {
  if (t > HOOK_END + 0.35) return null;
  const out = tween(t, HOOK_END - 0.05, 0.35, EASE_IN);
  const shake = t > 1.62 && t < 2.1 ? Math.sin((t - 1.62) * 70) * 10 * (1 - (t - 1.62) / 0.48) : 0;
  const packs = RANKS.filter((r) => r.img);
  return (
    <AbsoluteFill style={{opacity: 1 - out, translate: `${shake}px ${-out * 80}px`}}>
      {packs.map((r, i) => {
        const k = popAt(t, 0.12 + i * 0.14);
        const ang = (i - 3) * 9;
        const x = 540 + (i - 3) * 118 - 150;
        const y = 420 + Math.abs(i - 3) * 22 - 150;
        return (
          <div key={r.name} style={{position: 'absolute', left: x, top: y, width: 300, height: 300, borderRadius: 26, background: W, boxShadow: '0 18px 36px -14px rgba(0,0,0,0.45)', padding: 16, boxSizing: 'border-box',
            rotate: `${ang}deg`, scale: `${lerp(Math.min(1.06, k), 0.4, 1)}`, opacity: Math.min(1, k * 3), zIndex: 10 - Math.abs(i - 3)}}>
            <Img src={staticFile(r.img!)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// Rank card: pack on the left, brand + score on the right. The next card slides in over the last.
// ------------------------------------------------------------------------------------------------
const CARD = {x: 70, y: 130, w: 940, h: 470};
const Card: React.FC<{t: number; r: Rank}> = ({t, r}) => {
  const enter = tween(t, r.start, 0.42, EASE_OUT);
  const leave = tween(t, r.end - 0.02, 0.38, EASE_IN);
  if (t < r.start - 0.02 || t > r.end + 0.4) return null;
  const x = lerp(enter, 1100, 0) - leave * 1100;
  const blur = (1 - enter) * 14 + leave * 14;
  const k = popAt(t, r.at);
  const sc = parseFloat(r.score);
  const col = colorOf(sc);
  const mystery = !r.img;
  const win = mystery ? tween(t, WINNER_AT, 0.4, EASE_OUT) : 0;
  return (
    <div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, translate: `${x}px 0`, filter: blur > 0.3 ? `blur(${blur}px)` : undefined}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: 40, background: mystery ? 'linear-gradient(160deg, #2A2418, #141210)' : W, boxShadow: '0 30px 60px -24px rgba(0,0,0,0.5)',
        border: mystery ? `3px solid ${lerp(win, 0, 1) > 0.5 ? CHEESE : 'rgba(255,199,44,0.45)'}` : 'none'}} />
      {/* pack */}
      <div style={{position: 'absolute', left: 30, top: 30, width: 410, height: 410, borderRadius: 28, background: mystery ? 'rgba(255,255,255,0.04)' : '#F6F2EA', overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        {mystery ? (
          <>
            <div style={{width: 300, height: 230, borderRadius: 24, background: 'linear-gradient(135deg, #5A4A22, #2E2614)', filter: 'blur(6px)', rotate: '-6deg'}} />
            <span style={{position: 'absolute', fontFamily: ANTON, fontSize: 240, color: CHEESE, textShadow: `0 0 40px rgba(255,199,44,${0.4 + 0.3 * Math.sin(t * 5)})`}}>?</span>
          </>
        ) : (
          <Img src={staticFile(r.img!)} style={{width: '92%', height: '92%', objectFit: 'contain', scale: `${lerp(clamp((t - r.start) / 6), 1, 1.05)}`}} />
        )}
      </div>
      {/* label + score */}
      <div style={{position: 'absolute', left: 480, right: 30, top: 40, bottom: 40, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 6}}>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 28, letterSpacing: 4, color: mystery ? 'rgba(255,255,255,0.6)' : '#8A8378'}}>{mystery ? 'THE WINNER' : `${r.n} / 8`}</span>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: r.name.length > 10 ? 52 : 64, lineHeight: 1.02, letterSpacing: -1.5, color: mystery ? W : INK}}>{mystery ? 'Mystery cheese' : r.name}</span>
        <div style={{marginTop: 18, display: 'flex', alignItems: 'baseline', gap: 6, opacity: Math.min(1, k * 3), scale: `${lerp(Math.min(1.08, k), 1.6, 1)}`, transformOrigin: 'left center'}}>
          <span style={{fontFamily: ANTON, fontSize: 168, lineHeight: 0.9, color: mystery ? CHEESE : col, textShadow: mystery ? '0 0 30px rgba(255,199,44,0.55)' : 'none'}}>{r.score}</span>
          <span style={{fontFamily: ANTON, fontSize: 70, color: mystery ? 'rgba(255,255,255,0.55)' : '#B7B0A4'}}>/10</span>
        </div>
      </div>
      {mystery && win > 0 ? (
        <div style={{position: 'absolute', right: -14, top: -26, padding: '10px 24px', borderRadius: 999, background: CHEESE, boxShadow: '0 12px 28px -10px rgba(0,0,0,0.6)',
          fontFamily: GROT, fontWeight: 800, fontSize: 34, color: INK, scale: `${lerp(Math.min(1.08, popAt(t, WINNER_AT)), 0.4, 1)}`, rotate: '6deg'}}>Clear winner</div>
      ) : null}
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// Subtitles on her chest: clean white, scores and key words in cheese yellow.
// ------------------------------------------------------------------------------------------------
type Cw = {text: string; start: number; end: number; k: boolean};
const CH = captions as Cw[][];
const Subs: React.FC<{t: number}> = ({t}) => {
  let ci = -1;
  CH.forEach((c, i) => {
    if (c[0].start - 0.04 <= t) ci = i;
  });
  if (ci < 0) return null;
  const c = CH[ci];
  const next = CH[ci + 1];
  if (t > c[c.length - 1].end + 0.7 && (!next || t < next[0].start - 0.04)) return null;
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 1440, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 18px'}}>
      {c.map((w, i) => {
        const p = tween(t, w.start - 0.04, 0.16, EASE_OUT);
        return (
          <span key={i} style={{fontFamily: GROT, fontWeight: 800, fontSize: 70, lineHeight: 1.1, letterSpacing: -1, color: w.k ? CHEESE : W,
            WebkitTextStroke: '9px rgba(0,0,0,0.85)', paintOrder: 'stroke fill', textShadow: '0 6px 18px rgba(0,0,0,0.45)',
            opacity: 0.35 + 0.65 * p, scale: `${lerp(p, 0.92, 1)}`, display: 'inline-block'}}>{w.text}</span>
        );
      })}
    </div>
  );
};

export const CheeseReel: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Her t={t} />
      <Fan t={t} />
      {RANKS.map((r) => (
        <Card key={r.n} t={t} r={r} />
      ))}
      <Subs t={t} />
    </AbsoluteFill>
  );
};
void SERIF;
