import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import {ANTON, popAt} from '../series/kit2';
import {BRAND, GROT} from '../ads/extras';
import plan from './plan.json';

/**
 * Case study 2 (Varuna), in the style of the Priya v2 reel: word-by-word "lp" subtitles on her chest with one
 * green key run, occasional key words behind her head, a hook page, stickers and cards above her head, full-screen
 * gym clip / before-after / call testimonial, COACH rising behind her and the PeakX end card.
 * Layers (behind / front / top) are composited over her HDR footage by scripts/varuna_hdr.py.
 */
const TIGHT = 'Inter Tight';
const MONT = 'Montserrat';
loadFont({family: TIGHT, url: staticFile('fonts/InterTight.ttf'), weight: '100 900'});
loadFont({family: MONT, url: staticFile('fonts/montserrat-latin-900-normal.woff2'), weight: '900'});

export const FPS = 30;
const W = '#FFFFFF';
const INK = '#121212';
const GREEN = BRAND;
const COACH_GREEN = '#14B83A';
type Ev = Record<string, number>;
const P = plan as unknown as {
  chunks: {toks: string[]; times: number[]; keys: boolean[]; depth: boolean; e: number}[];
  test: {text: string; s: number; e: number}[];
  ev: {S0: number; G: number; END: number; FRAMES: number} & Record<string, Ev>;
  zoom: {a: number; b: number; s: number}[];
};
export const S0 = P.ev.S0;
export const G = P.ev.G;
export const END = P.ev.END;
export const VARUNA_FRAMES = P.ev.FRAMES;
const E = P.ev;
// screen windows (output seconds), trimmed so no two screens ever overlap
export const HOOK = {a: 0, b: 3.18, before: E.hook.before, after: E.hook.after, strike: 2.95};
export const VAR = {a: E.varuna.a, b: 6.55, three: E.varuna.three, biz: E.varuna.biz, uae: E.varuna.uae};
export const DAY = {a: E.day.a, b: 10.28, kids: E.day.kids, work: E.day.work};
export const TODO = {a: E.todo.a, b: 13.15, last: E.todo.last};
export const BHAV = {a: E.bhav.a, b: 15.3};
export const FOOD = {a: E.food.a, b: 20.45, same: 18.367};
export const GYM = {a: 20.787, b: 24.55};
export const D15 = {a: E.d15.a + 0.1, b: 28.42, kg: E.d15.kg};
export const BA = {a: 28.7, b: 31.82, p2: E.ba.p2, days: 30.04, kg: E.ba.kg};
export const TEST = {a: S0, b: S0 + G};
export const COACH = {at: E.coach.at};
const inWin = (t: number, w: {a: number; b: number}, pad = 0) => t >= w.a - pad && t < w.b + pad;
const clamp = (x: number) => Math.max(0, Math.min(1, x));
const fadeWin = (t: number, w: {a: number; b: number}, fi = 0.25, fo = 0.25) => tween(t, w.a, fi, EASE_OUT) * (1 - tween(t, w.b, fo, EASE_IN));
export const zoom = (t: number) => P.zoom.find((z) => t >= z.a && t < z.b)?.s ?? 1;
export const ZOOM_ORIGIN = {x: 540, y: 900};

// ------------------------------------------------------------------------------------------------
// Subtitles (same "lp" look as the Priya reel)
// ------------------------------------------------------------------------------------------------
const LP_GLOW = 'drop-shadow(0 0 18px rgba(46,214,96,0.32)) drop-shadow(0 6px 14px rgba(0,0,0,0.5))';
const LP_SHADOW = '0 2px 12px rgba(0,0,0,0.7), 0 0 3px rgba(0,0,0,0.6)';
const LP_GREEN: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #B8FFCB 0%, #4BE77A 42%, #13B13E 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const LP_GREEN_DEEP: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #7CF5A0 0%, #2FD862 45%, #0E9C36 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const clean = (x: string) => x.replace(/[,.]$/, '');
const wIn = (t: number, at: number, d = 0.3) => tween(t, at - 0.05, d, EASE_OUT);
const LpSmall: React.FC<{t: number; at: number; text: string; size: number; color?: string; shadow?: boolean}> = ({t, at, text, size, color = W, shadow = true}) => {
  const p = wIn(t, at);
  return (
    <span style={{fontFamily: TIGHT, fontWeight: 600, fontSize: size, color, lineHeight: 1.1, letterSpacing: -0.5, whiteSpace: 'nowrap', display: 'inline-block', textShadow: shadow ? LP_SHADOW : undefined,
      opacity: p, translate: `0 ${(1 - p) * 12}px`, filter: p < 1 ? `blur(${(1 - p) * 8}px)` : undefined}}>{clean(text)}</span>
  );
};
const LpKey: React.FC<{t: number; at: number; text: string; size: number; deep?: boolean}> = ({t, at, text, size, deep}) => {
  const p = wIn(t, at, 0.4);
  return (
    <span style={{fontFamily: MONT, fontWeight: 900, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 0.98, whiteSpace: 'nowrap', display: 'inline-block', ...(deep ? LP_GREEN_DEEP : LP_GREEN),
      opacity: p, translate: `0 ${(1 - p) * size * 0.22}px`, scale: `${lerp(p, 1.1, 1)}`, filter: p < 1 ? `blur(${(1 - p) * 14}px) brightness(${lerp(p, 0.5, 1)})` : undefined}}>{clean(text)}</span>
  );
};
type Chunk = (typeof P.chunks)[number];
const keyRun = (c: Chunk): [number, number] | null => {
  const i = c.keys.findIndex((k) => k);
  if (i < 0) return null;
  let j = i;
  while (j < c.keys.length && c.keys[j]) j++;
  return [i, j];
};
const SUB_FROM = 2; // the first two lines live on the hook page
const chunkAt = (t: number) => {
  for (let n = P.chunks.length - 1; n >= 0; n--) {
    const c = P.chunks[n];
    if (t >= c.times[0] - 0.02) return t < c.e + 0.6 ? n : -1;
  }
  return -1;
};
const OVERLAY = [GYM, BA];
const LpSubs: React.FC<{t: number; where: 'behind' | 'top'}> = ({t, where}) => {
  if (t >= COACH.at - 0.1 || inWin(t, TEST, 0.0)) return null;
  const n = chunkAt(t);
  if (n < SUB_FROM) return null;
  const c = P.chunks[n];
  const next = P.chunks[n + 1]?.times[0] ?? c.e + 0.5;
  const out = 1 - tween(t, next - 0.13, 0.1, EASE_IN);
  // a line said just before the testimonial is gone by the time the call fills the screen
  const outT = c.e <= TEST.a + 0.01 ? 1 - tween(t, TEST.a - 0.14, 0.1, EASE_IN) : 1;
  if (out * outT <= 0) return null;
  const r = keyRun(c);
  const depth = c.depth && !!r;
  if (!depth && where === 'behind') return null;
  const pre = r ? c.toks.slice(0, r[0]) : c.toks;
  const key = r ? c.toks.slice(r[0], r[1]) : [];
  const post = r ? c.toks.slice(r[1]) : [];
  const at = (i: number) => c.times[i];
  const keyText = key.map(clean).join(' ');
  if (depth && where === 'top') {
    if (!post.length) return null;
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 1300, display: 'flex', justifyContent: 'center', columnGap: 18, opacity: out * outT}}>
        {post.map((w, i) => <LpSmall key={i} t={t} at={at(r![1] + i)} text={w} size={50} />)}
      </div>
    );
  }
  if (depth) {
    const size = Math.min(210, 990 / Math.max(4, keyText.length * 0.68));
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 500, display: 'flex', justifyContent: 'center', opacity: out * outT}}>
        <div style={{display: 'inline-flex', flexDirection: 'column', alignItems: 'stretch'}}>
          <div style={{display: 'flex', columnGap: 14, paddingLeft: size * 0.06, height: 52}}>
            {pre.map((w, i) => <LpSmall key={i} t={t} at={at(i)} text={w} size={44} color={INK} shadow={false} />)}
          </div>
          <div style={{display: 'flex', justifyContent: 'center', columnGap: size * 0.24, marginTop: -size * 0.1, filter: 'drop-shadow(0 10px 22px rgba(0,0,0,0.28))'}}>
            {key.map((w, i) => <LpKey key={i} t={t} at={at(r![0] + i)} text={w} size={size} deep />)}
          </div>
        </div>
      </div>
    );
  }
  const overlay = OVERLAY.some((w) => inWin(t, w, 0.1));
  const size = Math.min(overlay ? 96 : 112, 900 / Math.max(4, keyText.length * 0.72));
  const small = key.length ? 44 : 50;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: overlay ? 1430 : 1290, display: 'flex', justifyContent: 'center', opacity: out * outT}}>
      <div style={{display: 'inline-flex', flexDirection: 'column', alignItems: 'stretch', maxWidth: 960}}>
        {pre.length ? (
          <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: key.length && pre.length > 1 ? 'space-between' : key.length ? 'flex-start' : 'center', columnGap: 16, paddingLeft: key.length ? size * 0.05 : 0, paddingRight: key.length ? size * 0.05 : 0}}>
            {pre.map((w, i) => <LpSmall key={i} t={t} at={at(i)} text={w} size={small} />)}
          </div>
        ) : null}
        {key.length ? (
          <div style={{display: 'flex', justifyContent: 'center', columnGap: size * 0.24, filter: LP_GLOW}}>
            {key.map((w, i) => <LpKey key={i} t={t} at={at(r![0] + i)} text={w} size={size} />)}
          </div>
        ) : null}
        {post.length ? (
          <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: key.length ? 'flex-end' : 'center', columnGap: 14, paddingRight: size * 0.05}}>
            {post.map((w, i) => <LpSmall key={i} t={t} at={at((r ? r[1] : 0) + i)} text={w} size={key.length ? 40 : small} />)}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// Hook page: "That's Varuna, and no, she wasn't on Ozempic." with her before / after popping in
// ------------------------------------------------------------------------------------------------
const HOOK_WORDS = P.chunks.slice(0, 2).flatMap((c) => c.toks.map((tk, i) => ({tk, at: c.times[i], k: c.keys[i]})));
const HOOK_LINES = [[0], [1], [2, 3, 4], [5, 6], [7]];
const Hook: React.FC<{t: number}> = ({t}) => {
  if (t >= HOOK.b + 0.42) return null;
  const out = tween(t, HOOK.b, 0.4, EASE_IN);
  const photo = (src: string, a: number, x: number, label: string, pos: string) => {
    if (t < a) return null;
    const k = popAt(t, a);
    return (
      <div style={{position: 'absolute', left: x, top: 62, width: 214, height: 466, overflow: 'hidden', borderRadius: 14, scale: `${lerp(Math.min(1.04, k), 0.85, 1)}`, opacity: Math.min(1, k * 3)}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos}} />
        <div style={{position: 'absolute', left: 12, top: 12, padding: '5px 12px 6px', borderRadius: 8, background: 'rgba(0,0,0,0.6)', fontFamily: TIGHT, fontWeight: 700, fontSize: 24, color: W}}>{label}</div>
      </div>
    );
  };
  const strike = tween(t, HOOK.strike, 0.28, EASE_OUT);
  return (
    <AbsoluteFill style={{translate: `0 ${-out * 660}px`, filter: out > 0.02 ? `blur(${out * 7}px)` : undefined}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 590, background: '#0D0D0F', boxShadow: out > 0 ? '0 24px 40px -10px rgba(0,0,0,0.45)' : undefined}} />
      {photo('varuna/hook_before.jpg', HOOK.before, 44, 'Before', '50% 30%')}
      {photo('varuna/hook_after.jpg', HOOK.after, 274, 'After', '50% 30%')}
      <div style={{position: 'absolute', left: 540, top: 70, fontFamily: TIGHT, fontSize: 92, lineHeight: 0.92, letterSpacing: -2.8}}>
        {HOOK_LINES.map((ln, li) => (
          <div key={li} style={{whiteSpace: 'nowrap', position: 'relative', display: 'table'}}>
            {ln.map((i, j) => {
              const w = HOOK_WORDS[i];
              if (!w || t < w.at - 0.02) return null;
              return (
                <span key={i} style={{fontWeight: w.k ? 800 : 500, color: w.k ? GREEN : W}}>
                  {j ? ' ' : ''}
                  {w.tk}
                </span>
              );
            })}
            {li === 4 && strike > 0 ? (
              <div style={{position: 'absolute', left: -6, top: '54%', height: 10, borderRadius: 6, background: '#FF4747', width: `calc(${strike * 100}% + 12px)`, boxShadow: '0 2px 10px rgba(0,0,0,0.4)'}} />
            ) : null}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// Name tags (green name block + black role blocks) with a connector arrow to the person
// ------------------------------------------------------------------------------------------------
type Pt = [number, number];
const Connector: React.FC<{from: Pt; c1: Pt; c2: Pt; to: Pt; d: number; color: string}> = ({from, c1, c2, to, d, color}) => {
  const path = `M${from[0]} ${from[1]} C ${c1[0]} ${c1[1]}, ${c2[0]} ${c2[1]}, ${to[0]} ${to[1]}`;
  const ang = Math.atan2(to[1] - c2[1], to[0] - c2[0]);
  const L = 26, A = 0.55;
  const head = `M${to[0] - L * Math.cos(ang - A)} ${to[1] - L * Math.sin(ang - A)} L${to[0]} ${to[1]} L${to[0] - L * Math.cos(ang + A)} ${to[1] - L * Math.sin(ang + A)}`;
  const hv = d > 0.9 ? 1 : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
      <path d={path} fill="none" stroke="#fff" strokeWidth={15} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      <path d={head} fill="none" stroke="#fff" strokeWidth={15} strokeLinecap="round" strokeLinejoin="round" opacity={hv} />
      <path d={path} fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      <path d={head} fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" opacity={hv} />
    </svg>
  );
};
const SH = '0 14px 30px -12px rgba(0,0,0,0.5)';
const NameBlock: React.FC<{t: number; at: number; text: string}> = ({t, at, text}) => {
  const p = tween(t, at, 0.4, EASE_OUT);
  return <div style={{background: COACH_GREEN, color: W, fontFamily: TIGHT, fontWeight: 800, fontSize: 64, lineHeight: 1, padding: '10px 22px 14px', borderRadius: 12, boxShadow: SH, clipPath: `inset(0 ${(1 - p) * 100}% 0 0 round 12px)`}}>{text}</div>;
};
const RoleBlock: React.FC<{t: number; at: number; text: string}> = ({t, at, text}) => {
  const p = tween(t, at, 0.4, EASE_OUT);
  if (t < at - 0.02) return null;
  return <div style={{background: '#111', color: W, fontFamily: TIGHT, fontWeight: 600, fontSize: 36, lineHeight: 1, padding: '10px 18px 12px', borderRadius: 10, boxShadow: SH, clipPath: `inset(0 ${(1 - p) * 100}% 0 0 round 10px)`}}>{text}</div>;
};
const OUTLINE = 'drop-shadow(6px 0 0 #fff) drop-shadow(-6px 0 0 #fff) drop-shadow(0 6px 0 #fff) drop-shadow(0 -6px 0 #fff) drop-shadow(0 16px 24px rgba(0,0,0,0.35))';
const VarunaSticker: React.FC<{t: number}> = ({t}) => {
  if (t < VAR.a || t > VAR.b + 0.3) return null;
  const k = popAt(t, VAR.a);
  const o = 1 - tween(t, VAR.b, 0.3, EASE_IN);
  const d = tween(t, VAR.a + 0.35, 0.5, EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', right: 70, top: 56, height: 580, scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3), transformOrigin: '50% 100%'}}>
        <Img src={staticFile('varuna/varuna_cut.png')} style={{height: 580, filter: OUTLINE}} />
      </div>
      <div style={{position: 'absolute', left: 70, top: 150, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 8}}>
        <NameBlock t={t} at={VAR.a + 0.2} text="Varuna" />
        <RoleBlock t={t} at={VAR.three} text="Mother of 3" />
        <RoleBlock t={t} at={VAR.biz} text="Business owner, UAE" />
      </div>
      <Connector from={[340, 160]} c1={[470, 70]} c2={[620, 80]} to={[722, 150]} d={d} color={COACH_GREEN} />
    </AbsoluteFill>
  );
};
const BhavikaTag: React.FC<{t: number}> = ({t}) => {
  if (t < BHAV.a || t > BHAV.b + 0.3) return null;
  const o = 1 - tween(t, BHAV.b, 0.3, EASE_IN);
  const d = tween(t, BHAV.a + 0.3, 0.5, EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
        <NameBlock t={t} at={BHAV.a + 0.1} text="Bhavika" />
        <RoleBlock t={t} at={BHAV.a + 0.22} text="Founder, PeakX" />
      </div>
      <Connector from={[675, 478]} c1={[790, 478]} c2={[790, 620]} to={[660, 676]} d={d} color={COACH_GREEN} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// Cards above her head
// ------------------------------------------------------------------------------------------------
const CARD: React.CSSProperties = {background: W, borderRadius: 30, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.5)'};
const popStyle = (t: number, at: number, from = 0.8): React.CSSProperties => {
  const k = popAt(t, at);
  return {scale: `${lerp(Math.min(1.04, k), from, 1)}`, opacity: Math.min(1, k * 3)};
};
const Emoji: React.FC<{name: string; size: number}> = ({name, size}) => <Img src={staticFile(`varuna/emoji/${name}.png`)} style={{width: size, height: size}} />;

const DayCard: React.FC<{t: number}> = ({t}) => {
  if (t < DAY.a || t > DAY.b + 0.3) return null;
  const o = 1 - tween(t, DAY.b, 0.3, EASE_IN);
  const half = (at: number, em: string, small: string, big: string) => {
    if (t < at - 0.02) return <div style={{width: 330}} />;
    return (
      <div style={{width: 330, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, ...popStyle(t, at, 0.6)}}>
        <Emoji name={em} size={150} />
        <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 34, color: '#7A7A7A', lineHeight: 1}}>{small}</div>
        <div style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 62, color: INK, lineHeight: 1, letterSpacing: -1.5}}>{big}</div>
      </div>
    );
  };
  const line = tween(t, DAY.kids + 0.2, Math.max(0.3, DAY.work - DAY.kids - 0.2), EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 120, top: 130, width: 840, height: 400, ...CARD, ...popStyle(t, DAY.a, 0.85), display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 50px', boxSizing: 'border-box'}}>
        {half(DAY.kids, 'sunrise', 'Starts with', 'Kids')}
        <div style={{position: 'absolute', left: 330, top: 160, width: 180, height: 8, borderRadius: 4, background: '#E6E6E6'}}>
          <div style={{width: `${line * 100}%`, height: 8, borderRadius: 4, background: COACH_GREEN}} />
        </div>
        {half(DAY.work, 'moon', 'Ends with', 'Work')}
      </div>
    </AbsoluteFill>
  );
};

const TodoCard: React.FC<{t: number}> = ({t}) => {
  if (t < TODO.a || t > TODO.b + 0.3) return null;
  const o = 1 - tween(t, TODO.b, 0.3, EASE_IN);
  const items: {txt: string; at: number; done: boolean}[] = [
    {txt: 'School run', at: TODO.a + 0.3, done: true},
    {txt: 'Client meetings', at: TODO.a + 0.75, done: true},
    {txt: 'Family dinner', at: TODO.a + 1.2, done: true},
    {txt: 'Her health', at: TODO.last, done: false},
  ];
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 230, top: 96, width: 620, ...CARD, ...popStyle(t, TODO.a, 0.85), padding: '30px 44px 30px', boxSizing: 'border-box'}}>
        <div style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 34, color: '#8A8A8A', letterSpacing: 0.5, marginBottom: 14}}>To-do today</div>
        {items.map((it, i) => {
          if (t < it.at - 0.02) return <div key={i} style={{height: 92}} />;
          const p = tween(t, it.at, 0.35, EASE_OUT);
          const tick = it.done ? tween(t, it.at + 0.15, 0.3, EASE_OUT) : 0;
          return (
            <div key={i} style={{height: 92, display: 'flex', alignItems: 'center', gap: 26, opacity: p * (it.done ? 1 : 0.5), translate: `${(1 - p) * -30}px 0`}}>
              <div style={{width: 56, height: 56, borderRadius: 14, border: `5px solid ${it.done ? COACH_GREEN : '#BDBDBD'}`, background: it.done ? COACH_GREEN : W, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                {it.done ? (
                  <svg width={36} height={36} viewBox="0 0 36 36">
                    <path d="M6 19 L14 27 L30 9" fill="none" stroke={W} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tick} />
                  </svg>
                ) : null}
              </div>
              <div style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 54, color: INK, letterSpacing: -1, lineHeight: 1}}>{it.txt}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Pill: React.FC<{t: number; at: number; text: string; green?: boolean; size?: number}> = ({t, at, text, green, size = 40}) => {
  if (t < at - 0.02) return null;
  return (
    <div style={{padding: '12px 28px 14px', borderRadius: 999, background: green ? COACH_GREEN : W, color: green ? W : INK, boxShadow: SH, fontFamily: TIGHT, fontWeight: 800, fontSize: size, lineHeight: 1, whiteSpace: 'nowrap', ...popStyle(t, at, 0.5)}}>{text}</div>
  );
};

const PhotoCard: React.FC<{t: number; w: {a: number; b: number}; src: string; x: number; y: number; width: number; height: number; pos?: string; children?: React.ReactNode}> = ({t, w, src, x, y, width, height, pos = '50% 50%', children}) => {
  if (t < w.a || t > w.b + 0.3) return null;
  const o = 1 - tween(t, w.b, 0.3, EASE_IN);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: x, top: y, width, height, borderRadius: 28, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, w.a, 0.75)}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos}} />
      </div>
      {children}
    </AbsoluteFill>
  );
};
const FoodCard: React.FC<{t: number}> = ({t}) => (
  <PhotoCard t={t} w={FOOD} src="varuna/food.jpg" x={300} y={80} width={480} height={500} pos="50% 50%">
    <div style={{position: 'absolute', left: 0, right: 0, top: 548, display: 'flex', justifyContent: 'center'}}>
      <Pill t={t} at={FOOD.same} text="Same food as her family" size={38} />
    </div>
  </PhotoCard>
);
const Day15Card: React.FC<{t: number}> = ({t}) => (
  <PhotoCard t={t} w={D15} src="varuna/day15.jpg" x={280} y={70} width={520} height={520}>
    <div style={{position: 'absolute', left: 690, top: 46}}>
      <Pill t={t} at={D15.kg} text="−2.5 kg" green size={54} />
    </div>
  </PhotoCard>
);

// ------------------------------------------------------------------------------------------------
// Full-screen moments
// ------------------------------------------------------------------------------------------------
const GymClip: React.FC<{t: number}> = ({t}) => {
  if (t < GYM.a - 0.02 || t > GYM.b + 0.3) return null;
  const o = fadeWin(t, GYM, 0.22, 0.28);
  const k = tween(t, GYM.a, 0.45, EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: o, background: '#0B0B0D'}}>
      <Sequence from={Math.round(GYM.a * FPS)} layout="none">
        <AbsoluteFill style={{filter: 'blur(40px) brightness(0.5)', scale: '1.3'}}>
          <OffthreadVideo src={staticFile('varuna/gym.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
        <div style={{position: 'absolute', left: 215, top: 150, width: 650, height: 1148, borderRadius: 30, overflow: 'hidden', boxShadow: '0 30px 70px -20px rgba(0,0,0,0.8)', scale: `${lerp(k, 0.92, 1)}`}}>
          <OffthreadVideo src={staticFile('varuna/gym.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
      </Sequence>
    </AbsoluteFill>
  );
};

const BeforeAfter: React.FC<{t: number}> = ({t}) => {
  if (t < BA.a - 0.02 || t > BA.b + 0.3) return null;
  const o = 1 - tween(t, BA.b, 0.28, EASE_IN);
  const bg = tween(t, BA.a, 0.3, EASE_OUT);
  const photo = (src: string, at: number, x: number) => {
    if (t < at - 0.02) return null;
    const k = popAt(t, at);
    return (
      <div style={{position: 'absolute', left: x, top: 230, width: 430, height: 860, borderRadius: 26, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 26px 50px -16px rgba(0,0,0,0.7)', scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3), translate: `0 ${lerp(Math.min(1, k), 60, 0)}px`}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 60%'}} />
      </div>
    );
  };
  const big = t >= BA.kg - 0.02 ? popAt(t, BA.kg) : 0;
  const waist = t >= BA.kg + 0.3 ? popAt(t, BA.kg + 0.3) : 0;
  return (
    <AbsoluteFill style={{opacity: o}}>
      {/* the HDR compositor blurs her footage underneath; this darkens it so the photos read */}
      <AbsoluteFill style={{background: 'rgba(8,8,10,0.45)', opacity: bg}} />
      {photo('varuna/ba_before.jpg', BA.a + 0.05, 92)}
      {photo('varuna/ba_after.jpg', BA.p2, 558)}
      <div style={{position: 'absolute', left: 0, right: 0, top: 128, display: 'flex', justifyContent: 'center'}}>
        <Pill t={t} at={BA.days} text="90 days" green size={50} />
      </div>
      {big > 0 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1112, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 34}}>
          <span style={{fontFamily: ANTON, fontSize: 150, lineHeight: 1, color: W, textShadow: '0 6px 20px rgba(0,0,0,0.55)', scale: `${lerp(Math.min(1.08, big), 0.5, 1)}`, opacity: Math.min(1, big * 3), display: 'inline-block'}}>−7 kg</span>
          {waist > 0 ? (
            <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 48, color: W, textShadow: '0 3px 12px rgba(0,0,0,0.6)', opacity: Math.min(1, waist * 3), translate: `${(1 - Math.min(1, waist)) * 30}px 0`, display: 'inline-block'}}>
              Waist <span style={{color: GREEN, fontWeight: 800}}>−7 in</span>
            </span>
          ) : null}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

const Testimonial: React.FC<{t: number}> = ({t}) => {
  if (t < TEST.a - 0.05 || t > TEST.b + 0.05) return null;
  const k = tween(t, TEST.a, 0.45, EASE_OUT);
  const sub = P.test.find((s) => t >= s.s - 0.05 && t < s.e);
  return (
    <AbsoluteFill style={{background: '#0B0B0D'}}>
      <Sequence from={Math.round(TEST.a * FPS)} layout="none">
        <AbsoluteFill style={{filter: 'blur(40px) brightness(0.45)', scale: '1.4'}}>
          <OffthreadVideo src={staticFile('varuna/testimonial.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
        <div style={{position: 'absolute', left: 90, top: 470, width: 900, height: 900, borderRadius: 30, overflow: 'hidden', boxShadow: '0 30px 70px -20px rgba(0,0,0,0.8)', scale: `${lerp(k, 0.92, 1)}`, opacity: k}}>
          <OffthreadVideo src={staticFile('varuna/testimonial.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
      </Sequence>
      <div style={{position: 'absolute', left: 0, right: 0, top: 380, display: 'flex', justifyContent: 'center', opacity: tween(t, TEST.a + 0.3, 0.4)}}>
        <span style={{padding: '10px 24px', borderRadius: 999, background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)', fontFamily: TIGHT, fontWeight: 700, fontSize: 34, color: W}}>Varuna, in her own words</span>
      </div>
      {sub ? (
        <div style={{position: 'absolute', left: 60, right: 60, top: 1420, textAlign: 'center', fontFamily: TIGHT, fontWeight: 600, fontSize: 50, lineHeight: 1.15, color: W, textShadow: LP_SHADOW, opacity: tween(t, sub.s - 0.05, 0.15)}}>{sub.text}</div>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// COACH behind her + end card
// ------------------------------------------------------------------------------------------------
const BehindCoach: React.FC<{t: number}> = ({t}) => {
  if (t < COACH.at - 0.05 || t >= END) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 530, display: 'flex', justifyContent: 'center', gap: 6}}>
      {'COACH'.split('').map((ch, i) => {
        const p = tween(t, COACH.at + i * 0.05, 0.4, EASE_OUT);
        return (
          <span key={i} style={{fontFamily: ANTON, fontSize: 330, lineHeight: 1, color: COACH_GREEN, WebkitTextStroke: '16px #050505', paintOrder: 'stroke fill', opacity: Math.min(1, p * 2), translate: `0 ${lerp(p, 160, 0)}px`, display: 'inline-block'}}>{ch}</span>
        );
      })}
    </div>
  );
};
const EndCard: React.FC<{t: number}> = ({t}) => {
  if (t < END - 0.02) return null;
  const s = (t - END) / 0.42;
  const cardIn = tween(t, END + 0.18, 0.01);
  const k = popAt(t, END + 0.45);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: '#050505', opacity: cardIn}} />
      {s < 1.2 ? <div style={{position: 'absolute', left: lerp(clamp(s), -1600, 1300), top: -400, width: 700, height: 2800, background: GREEN, rotate: '22deg'}} /> : null}
      {cardIn > 0 ? (
        <AbsoluteFill style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 46, opacity: Math.min(1, k * 3)}}>
          <Img src={staticFile('priya/peakx_key.png')} style={{width: 760, scale: `${lerp(Math.min(1.04, k), 0.85, 1)}`}} />
          <div style={{padding: '22px 48px', borderRadius: 999, background: GREEN, fontFamily: TIGHT, fontWeight: 800, fontSize: 46, color: '#06130A', letterSpacing: -0.5}}>Comment “COACH”</div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

const HerPreview: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{scale: `${zoom(t)}`, transformOrigin: `${ZOOM_ORIGIN.x}px ${ZOOM_ORIGIN.y}px`}}>
    <Sequence durationInFrames={Math.round(S0 * FPS)} layout="none">
      <OffthreadVideo src={staticFile('varuna/footage_1080.mp4')} muted style={{width: 1080, height: 1920}} />
    </Sequence>
    <Sequence from={Math.round((S0 + G) * FPS)} layout="none">
      <OffthreadVideo src={staticFile('varuna/footage_1080.mp4')} startFrom={Math.round(S0 * FPS)} muted style={{width: 1080, height: 1920}} />
    </Sequence>
  </AbsoluteFill>
);

export type VarunaOpts = {layer?: 'all' | 'behind' | 'front' | 'top'};
export const VarunaReel: React.FC<VarunaOpts> = ({layer = 'all'}) => {
  const t = useCurrentFrame() / FPS;
  const behind = (
    <>
      <LpSubs t={t} where="behind" />
      <AbsoluteFill style={{scale: `${zoom(t)}`, transformOrigin: `${ZOOM_ORIGIN.x}px ${ZOOM_ORIGIN.y}px`}}>
        <BehindCoach t={t} />
      </AbsoluteFill>
    </>
  );
  const front = (
    <>
      <Hook t={t} />
      <VarunaSticker t={t} />
      <DayCard t={t} />
      <TodoCard t={t} />
      <BhavikaTag t={t} />
      <FoodCard t={t} />
      <GymClip t={t} />
      <Day15Card t={t} />
      <BeforeAfter t={t} />
      <Testimonial t={t} />
    </>
  );
  const top = (
    <>
      <LpSubs t={t} where="top" />
      <EndCard t={t} />
    </>
  );
  if (layer === 'behind') return <AbsoluteFill>{behind}</AbsoluteFill>;
  if (layer === 'front') return <AbsoluteFill>{front}</AbsoluteFill>;
  if (layer === 'top') return <AbsoluteFill>{top}</AbsoluteFill>;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <HerPreview t={t} />
      {behind}
      {front}
      {top}
    </AbsoluteFill>
  );
};
void GROT;
