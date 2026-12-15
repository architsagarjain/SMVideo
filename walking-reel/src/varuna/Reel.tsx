import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {EASE_IN, EASE_IN_OUT, EASE_OUT, lerp, tween} from '../theme';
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
    <div style={{position: 'absolute', left: 0, right: 0, top: inWin(t, GYM, 0.1) ? 1545 : overlay ? 1430 : 1290, display: 'flex', justifyContent: 'center', opacity: out * outT}}>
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
      <Connector from={[372, 178]} c1={[470, 70]} c2={[620, 80]} to={[722, 150]} d={d} color={COACH_GREEN} />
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
      <Connector from={[730, 474]} c1={[830, 474]} c2={[830, 630]} to={[668, 680]} d={d} color={COACH_GREEN} />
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
        <div style={{position: 'absolute', left: 230, top: 960 - 548, width: 620, height: 1096, borderRadius: 30, overflow: 'hidden', boxShadow: '0 30px 70px -20px rgba(0,0,0,0.8)', scale: `${lerp(k, 0.92, 1)}`}}>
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

// ------------------------------------------------------------------------------------------------
// Option designs for screens 3, 4, 7, 9 and 10 (picked with the `opt` prop, A–D)
// ------------------------------------------------------------------------------------------------
export type Opt = 'A' | 'B' | 'C' | 'D';
const HAND = 'Caveat';
loadFont({family: HAND, url: staticFile('fonts/Caveat.ttf'), weight: '400 700'});
const mix = (a: string, b: string, p: number) => {
  const h = (s: string) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
  const x = h(a), y = h(b);
  return `rgb(${x.map((v, i) => Math.round(lerp(clamp(p), v, y[i]))).join(',')})`;
};
const winOut = (t: number, w: {a: number; b: number}) => (t < w.a || t > w.b + 0.3 ? 0 : 1 - tween(t, w.b, 0.3, EASE_IN));

// ---------- 3. Her day ----------
const DayOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const vis = winOut(t, DAY);
  if (!vis) return null;
  const night = tween(t, DAY.kids + 0.3, Math.max(0.4, DAY.work - DAY.kids - 0.2), EASE_OUT);
  if (o === 'A') {
    // clock: the hands sweep from 7 AM to 11 PM while the face turns from sunrise to night
    const hours = lerp(night, 7, 23);
    const hA = (hours % 12) * 30, mA = (hours % 1) * 360 + night * 360 * 16;
    const tag = (at: number, em: string, time: string, word: string, left: boolean) =>
      t < at - 0.02 ? null : (
        <div style={{position: 'absolute', top: 250, [left ? 'left' : 'right']: 34, display: 'flex', alignItems: 'center', gap: 14, background: W, borderRadius: 26, padding: '14px 22px 14px 14px', boxShadow: SH, ...popStyle(t, at, 0.5)}}>
          <Emoji name={em} size={84} />
          <div style={{fontFamily: TIGHT, lineHeight: 1}}>
            <div style={{fontWeight: 600, fontSize: 30, color: '#808080'}}>{time}</div>
            <div style={{fontWeight: 800, fontSize: 50, color: INK, letterSpacing: -1, marginTop: 4}}>{word}</div>
          </div>
        </div>
      );
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 330, top: 110, width: 420, height: 420, borderRadius: 999, background: `radial-gradient(circle at 50% 35%, ${mix('#FFE9B8', '#2A3766', night)}, ${mix('#FFB36B', '#10162E', night)})`, border: `12px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, DAY.a, 0.8)}}>
          {Array.from({length: 12}, (_, i) => (
            <div key={i} style={{position: 'absolute', left: 197, top: 14, width: 6, height: i % 3 ? 16 : 30, borderRadius: 3, background: night > 0.5 ? 'rgba(255,255,255,0.8)' : 'rgba(40,30,20,0.55)', transformOrigin: '3px 184px', rotate: `${i * 30}deg`}} />
          ))}
          <div style={{position: 'absolute', left: 193, top: 90, width: 14, height: 112, borderRadius: 7, background: night > 0.5 ? W : INK, transformOrigin: '7px 108px', rotate: `${hA}deg`}} />
          <div style={{position: 'absolute', left: 196, top: 40, width: 8, height: 162, borderRadius: 4, background: COACH_GREEN, transformOrigin: '4px 158px', rotate: `${mA}deg`}} />
          <div style={{position: 'absolute', left: 184, top: 184, width: 32, height: 32, borderRadius: 99, background: COACH_GREEN, border: `5px solid ${W}`, boxSizing: 'border-box'}} />
        </div>
        {tag(DAY.kids, 'child', '7 AM', 'Kids', true)}
        {tag(DAY.work, 'womanlaptop', '11 PM', 'Work', false)}
      </AbsoluteFill>
    );
  }
  if (o === 'B') {
    // sky: one card, the sun travels an arc and the sky turns to night
    const ang = Math.PI * (1 - night);
    const sx = 450 + Math.cos(ang) * 330, sy = 250 - Math.sin(ang) * 170;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 90, top: 100, width: 900, height: 470, borderRadius: 34, overflow: 'hidden', boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', border: `6px solid ${W}`,
          background: `linear-gradient(180deg, ${mix('#FFB36B', '#0B1230', night)} 0%, ${mix('#FFD9A0', '#1E2A5C', night)} 60%, ${mix('#FFF1D6', '#2C3A73', night)} 100%)`, ...popStyle(t, DAY.a, 0.85)}}>
          {[[120, 70], [260, 140], [520, 60], [700, 120], [820, 50], [400, 110], [610, 190]].map(([x, y], i) => (
            <div key={i} style={{position: 'absolute', left: x, top: y, width: 6, height: 6, borderRadius: 9, background: W, opacity: clamp(night * 2 - 1)}} />
          ))}
          <svg width={900} height={470} style={{position: 'absolute', left: 0, top: 0}}>
            <path d="M120 250 A 330 170 0 0 1 780 250" fill="none" stroke="rgba(255,255,255,0.55)" strokeWidth={4} strokeDasharray="10 12" />
          </svg>
          <div style={{position: 'absolute', left: sx - 50, top: sy - 50, width: 100, height: 100, borderRadius: 99, background: night < 0.5 ? '#FFD23F' : '#F4F1E6', boxShadow: night < 0.5 ? '0 0 50px 16px rgba(255,200,60,0.7)' : '0 0 40px 10px rgba(255,255,255,0.35)'}} />
          {t >= DAY.kids - 0.02 ? (
            <div style={{position: 'absolute', left: 40, bottom: 34, display: 'flex', alignItems: 'center', gap: 12, ...popStyle(t, DAY.kids, 0.5)}}>
              <Emoji name="child" size={80} />
              <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 52, color: night > 0.6 ? W : INK, letterSpacing: -1}}>Kids</span>
            </div>
          ) : null}
          {t >= DAY.work - 0.02 ? (
            <div style={{position: 'absolute', right: 40, bottom: 34, display: 'flex', alignItems: 'center', gap: 12, ...popStyle(t, DAY.work, 0.5)}}>
              <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 52, color: W, letterSpacing: -1}}>Work</span>
              <Emoji name="womanlaptop" size={80} />
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    );
  }
  if (o === 'C') {
    // calendar day view filling up, block by block
    const rows = [
      {at: DAY.kids - 0.4, h: '7 AM', txt: 'Breakfast & school run', c: '#FFD9A8', ink: '#8A4B00'},
      {at: DAY.kids + 0.15, h: '3 PM', txt: 'Pick-up & homework', c: '#FFE7A3', ink: '#7A5A00'},
      {at: DAY.work - 0.35, h: '8 PM', txt: 'Dinner & bedtime', c: '#D9E4FF', ink: '#24408F'},
      {at: DAY.work, h: '10 PM', txt: 'Client calls', c: '#CFF5DA', ink: '#0E7A31'},
    ];
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 200, top: 90, width: 680, ...CARD, padding: '26px 34px 30px', boxSizing: 'border-box', ...popStyle(t, DAY.a, 0.85)}}>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 16}}>
            <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 44, color: INK, letterSpacing: -1}}>Her day</span>
            {t >= DAY.work + 0.2 ? <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 28, color: '#E5484D', ...popStyle(t, DAY.work + 0.2, 0.5)}}>FULLY BOOKED</span> : null}
          </div>
          {rows.map((r, i) => (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 20, height: 96, borderTop: '2px solid #EFEFEF'}}>
              <span style={{width: 92, fontFamily: TIGHT, fontWeight: 600, fontSize: 28, color: '#9A9A9A'}}>{r.h}</span>
              {t >= r.at - 0.02 ? (
                <div style={{flex: 1, height: 72, borderRadius: 14, background: r.c, borderLeft: `8px solid ${r.ink}`, display: 'flex', alignItems: 'center', paddingLeft: 18, fontFamily: TIGHT, fontWeight: 700, fontSize: 36, color: r.ink,
                  clipPath: `inset(0 ${(1 - tween(t, r.at, 0.35, EASE_OUT)) * 100}% 0 0 round 14px)`}}>{r.txt}</div>
              ) : null}
            </div>
          ))}
        </div>
      </AbsoluteFill>
    );
  }
  // D: day / night split card, the night half wipes in on "work"
  const wipe = tween(t, DAY.work - 0.1, 0.45, EASE_OUT);
  const half = (em: string, small: string, big: string, dark: boolean) => (
    <div style={{width: 450, height: 430, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8, background: dark ? '#111833' : '#FFF3D6'}}>
      <Emoji name={em} size={160} />
      <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 32, color: dark ? 'rgba(255,255,255,0.6)' : '#9A7A40', lineHeight: 1}}>{small}</div>
      <div style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 66, color: dark ? W : INK, letterSpacing: -1.5, lineHeight: 1}}>{big}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{opacity: vis}}>
      <div style={{position: 'absolute', left: 90, top: 110, width: 900, height: 430, borderRadius: 34, overflow: 'hidden', display: 'flex', border: `6px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, DAY.a, 0.85)}}>
        <div style={{opacity: t >= DAY.kids - 0.02 ? 1 : 0.0}}>{half('sunrise', 'Mornings', 'Kids', false)}</div>
        <div style={{clipPath: `inset(0 0 0 ${(1 - wipe) * 100}%)`}}>{half('moon', 'Nights', 'Work', true)}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- 4. To-do list ----------
const TODO_ITEMS = ['School run', 'Client meetings', 'Family dinner'];
const TodoOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const vis = winOut(t, TODO);
  if (!vis) return null;
  const ats = [TODO.a + 0.25, TODO.a + 0.7, TODO.a + 1.15];
  if (o === 'A') {
    // sticky notes slap onto the wall; "Her health" is a small faded note that slides off
    const note = (txt: string, at: number, x: number, i: number) =>
      t < at - 0.02 ? null : (
        <div key={i} style={{position: 'absolute', left: x, top: 100, width: 270, height: 250, background: ['#FFE97A', '#FFC9DD', '#B9F0C6'][i], boxShadow: '0 18px 30px -14px rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: 20, boxSizing: 'border-box',
          fontFamily: HAND, fontWeight: 700, fontSize: 64, lineHeight: 0.95, color: '#2B2B2B', ...popStyle(t, at, 1.4)}}>{txt}</div>
      );
    const fall = tween(t, TODO.last + 0.5, 0.5, EASE_IN);
    return (
      <AbsoluteFill style={{opacity: vis}}>
        {TODO_ITEMS.map((x, i) => note(x, ats[i], 60 + i * 330, i))}
        {t >= TODO.last - 0.02 ? (
          <div style={{position: 'absolute', left: 430, top: 395, width: 220, height: 130, background: '#E9E9E9', boxShadow: '0 12px 22px -12px rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontFamily: HAND, fontWeight: 700, fontSize: 50, color: '#8F8F8F', opacity: 0.92, translate: `0 ${fall * 40}px`, ...popStyle(t, TODO.last, 0.6)}}>Her health</div>
        ) : null}
      </AbsoluteFill>
    );
  }
  if (o === 'B') {
    // phone notifications stacking; "Her health" arrives snoozed
    const items = [
      {app: 'Calendar', txt: 'School run at 7:30', at: ats[0], c: '#FF6B4A'},
      {app: 'Meetings', txt: 'Client call in 5 min', at: ats[1], c: '#3E7BFA'},
      {app: 'Reminders', txt: 'Family dinner for 5', at: ats[2], c: '#F5B10A'},
      {app: 'Health', txt: 'Workout · snoozed again', at: TODO.last, c: '#B5B5B5', dim: true},
    ];
    const shown = items.filter((x) => t >= x.at - 0.02);
    return (
      <AbsoluteFill style={{opacity: vis}}>
        {shown.map((x, i) => {
          const p = tween(t, x.at, 0.4, EASE_OUT);
          return (
            <div key={x.app} style={{position: 'absolute', left: 100, top: 90 + i * 128 - (1 - p) * 60, width: 880, height: 112, borderRadius: 30, background: x.dim ? 'rgba(240,240,240,0.92)' : 'rgba(255,255,255,0.96)', boxShadow: SH, display: 'flex', alignItems: 'center', gap: 22, padding: '0 26px', boxSizing: 'border-box', opacity: p * (x.dim ? 0.8 : 1)}}>
              <div style={{width: 66, height: 66, borderRadius: 16, background: x.c, flexShrink: 0}} />
              <div style={{fontFamily: TIGHT, lineHeight: 1.05, flex: 1}}>
                <div style={{fontWeight: 700, fontSize: 28, color: '#8A8A8A'}}>{x.app}</div>
                <div style={{fontWeight: 700, fontSize: 40, color: x.dim ? '#8A8A8A' : INK, letterSpacing: -0.5}}>{x.txt}</div>
              </div>
              <span style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 26, color: '#A0A0A0'}}>now</span>
            </div>
          );
        })}
      </AbsoluteFill>
    );
  }
  if (o === 'C') {
    // priority list: "Her health" starts at #1 and gets pushed down to last
    const order = [{txt: 'Her health', at: TODO.a + 0.1}, ...TODO_ITEMS.map((txt, i) => ({txt, at: ats[i] + 0.1}))];
    const ypos = (k: number) => {
      // smooth: count partial progress of each later item
      const later = order.slice(k + 1).reduce((s, x) => s + tween(t, x.at, 0.35, EASE_OUT), 0);
      return later * 100;
    };
    const n = order.filter((x) => t >= x.at).length;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 230, top: 90, width: 620, height: 500, ...CARD, ...popStyle(t, TODO.a, 0.85), overflow: 'hidden'}}>
          <div style={{position: 'absolute', left: 40, top: 26, fontFamily: TIGHT, fontWeight: 700, fontSize: 32, color: '#8A8A8A'}}>Her priorities</div>
          {order.map((x, k) => {
            if (t < x.at - 0.02) return null;
            const p = tween(t, x.at, 0.35, EASE_OUT);
            const health = k === 0;
            const rank = order.slice(k + 1).filter((y) => t >= y.at).length + 1;
            const pushed = health ? tween(t, ats[0] + 0.1, 1.5, EASE_OUT) : 0;
            return (
              <div key={k} style={{position: 'absolute', left: 40, top: 86 + ypos(k), display: 'flex', alignItems: 'center', gap: 22, opacity: p * (health ? lerp(pushed, 1, 0.45) : 1)}}>
                <span style={{width: 70, fontFamily: ANTON, fontSize: 64, color: health ? '#B5B5B5' : COACH_GREEN, lineHeight: 1}}>#{health && n === 1 ? 1 : rank}</span>
                <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 52, color: health ? '#8F8F8F' : INK, letterSpacing: -1}}>{x.txt}</span>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    );
  }
  // D: her energy battery, used up by everyone else
  const segs = [
    {txt: 'Kids', w: 300, c: '#2FBF5B', at: ats[0]},
    {txt: 'Work', w: 250, c: '#3E7BFA', at: ats[1]},
    {txt: 'Home', w: 200, c: '#F5A524', at: ats[2]},
  ];
  const low = t >= TODO.last - 0.02;
  const blink = low ? 0.55 + 0.45 * Math.abs(Math.sin((t - TODO.last) * 6)) : 0;
  return (
    <AbsoluteFill style={{opacity: vis}}>
      <div style={{position: 'absolute', left: 80, top: 120, width: 920, ...CARD, padding: '30px 36px 34px', boxSizing: 'border-box', ...popStyle(t, TODO.a, 0.85)}}>
        <div style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 44, color: INK, letterSpacing: -1, marginBottom: 22}}>Her energy, every day</div>
        <div style={{display: 'flex', alignItems: 'center'}}>
          <div style={{width: 800, height: 150, borderRadius: 26, border: `8px solid ${INK}`, padding: 8, boxSizing: 'border-box', display: 'flex', gap: 6}}>
            {segs.map((s, i) => (
              <div key={i} style={{width: s.w * tween(t, s.at, 0.4, EASE_OUT), height: '100%', borderRadius: 12, background: s.c, display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden', fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: W}}>{s.txt}</div>
            ))}
            {low ? <div style={{width: 18, height: '100%', borderRadius: 8, background: '#E5484D', opacity: blink}} /> : null}
          </div>
          <div style={{width: 20, height: 60, borderRadius: '0 8px 8px 0', background: INK}} />
        </div>
        <div style={{height: 70, marginTop: 14, display: 'flex', justifyContent: 'flex-end', paddingRight: 20}}>
          {low ? <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 44, color: '#E5484D', ...popStyle(t, TODO.last, 0.5)}}>Her health: 2% left</span> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- 7. Home-cooked food ----------
const PLATE = 'varuna/food.jpg';
const Circle: React.FC<{size: number; x: number; y: number; t: number; at: number; ring?: string}> = ({size, x, y, t, at, ring = W}) =>
  t < at - 0.02 ? null : (
    <div style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: 999, overflow: 'hidden', border: `${Math.max(5, size / 40)}px solid ${ring}`, boxShadow: '0 20px 40px -16px rgba(0,0,0,0.55)', boxSizing: 'border-box', ...popStyle(t, at, 0.5)}}>
      <Img src={staticFile(PLATE)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 55%', scale: '1.25'}} />
    </div>
  );
const FoodOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const vis = winOut(t, FOOD);
  if (!vis) return null;
  if (o === 'A') {
    // the family table: her plate in the middle, the same plate for everyone around it
    const lab = (txt: string, x: number, y: number, w: number, at: number, green?: boolean) =>
      t < at - 0.02 ? null : <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: 'center', fontFamily: TIGHT, fontWeight: 800, fontSize: green ? 40 : 32, color: green ? W : INK, ...popStyle(t, at, 0.6)}}>
        <span style={{background: green ? COACH_GREEN : W, padding: '8px 18px 10px', borderRadius: 999, boxShadow: SH}}>{txt}</span>
      </div>;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <Circle size={330} x={375} y={90} t={t} at={FOOD.a} ring={COACH_GREEN} />
        {[[60, 170], [205, 330], [850, 170], [705, 330]].map(([x, y], i) => (
          <Circle key={i} size={170} x={x} y={y} t={t} at={FOOD.same + i * 0.12} />
        ))}
        {lab('Varuna', 375, 440, 330, FOOD.a + 0.2, true)}
        {lab('Same food for the whole family', 140, 540, 800, FOOD.same + 0.5)}
      </AbsoluteFill>
    );
  }
  if (o === 'B') {
    // plate spins in, ringed by turning text
    const spin = tween(t, FOOD.a, 0.7, EASE_OUT);
    const R = 262;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <svg width={1080} height={700} style={{position: 'absolute', left: 0, top: 0, opacity: tween(t, FOOD.a + 0.3, 0.4), rotate: `${(t - FOOD.a) * 14}deg`, transformOrigin: '540px 335px'}}>
          <defs>
            <path id="ringp" d={`M ${540 - R} 335 a ${R} ${R} 0 1 1 ${2 * R} 0 a ${R} ${R} 0 1 1 ${-2 * R} 0`} />
          </defs>
          <circle cx={540} cy={335} r={R + 30} fill="rgba(10,10,12,0.78)" />
          <circle cx={540} cy={335} r={R - 22} fill="none" />
          <text style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 38, letterSpacing: 6}} fill={W}>
            <textPath href="#ringp" startOffset="0">
              HOME-COOKED <tspan fill={GREEN}>•</tspan> SAME AS HER FAMILY <tspan fill={GREEN}>•</tspan> NO DIET FOOD <tspan fill={GREEN}>•</tspan>
            </textPath>
          </text>
        </svg>
        <div style={{position: 'absolute', left: 540 - 205, top: 335 - 205, width: 410, height: 410, borderRadius: 999, overflow: 'hidden', border: `8px solid ${W}`, boxSizing: 'border-box',
          rotate: `${lerp(spin, -120, 0)}deg`, scale: `${lerp(spin, 0.4, 1)}`, opacity: Math.min(1, spin * 3)}}>
          <Img src={staticFile(PLATE)} style={{width: '100%', height: '100%', objectFit: 'cover', scale: '1.25'}} />
        </div>
      </AbsoluteFill>
    );
  }
  if (o === 'C') {
    // "Diet food" gets crossed out, a green HOME-COOKED stamp slams onto the plate
    const cross = tween(t, FOOD.a + 0.45, 0.3, EASE_OUT);
    const st = t >= FOOD.same - 0.02 ? tween(t, FOOD.same, 0.25, EASE_OUT) : 0;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 300, top: 70, width: 480, height: 500, borderRadius: 28, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, FOOD.a, 0.75)}}>
          <Img src={staticFile(PLATE)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
        {t >= FOOD.a + 0.2 ? (
          <div style={{position: 'absolute', left: 40, top: 130, padding: '12px 24px 14px', borderRadius: 14, background: '#151515', fontFamily: TIGHT, fontWeight: 800, fontSize: 44, color: '#9A9A9A', boxShadow: SH, ...popStyle(t, FOOD.a + 0.2, 0.5)}}>
            <span style={{position: 'relative'}}>
              Diet food
              <span style={{position: 'absolute', left: -6, top: '52%', height: 8, borderRadius: 4, width: `calc(${cross * 100}% + 12px)`, background: '#FF4747'}} />
            </span>
          </div>
        ) : null}
        {st > 0 ? (
          <div style={{position: 'absolute', left: 540, top: 460, translate: '-50% 0', scale: `${lerp(st, 1.9, 1)}`, opacity: Math.min(1, st * 2), padding: '12px 30px 14px', borderRadius: 16, border: `7px solid ${COACH_GREEN}`, background: 'rgba(255,255,255,0.95)', fontFamily: TIGHT, fontWeight: 900, fontSize: 52, letterSpacing: 2, color: COACH_GREEN, whiteSpace: 'nowrap', boxShadow: SH}}>
            HOME-COOKED
          </div>
        ) : null}
      </AbsoluteFill>
    );
  }
  // D: plate in a circle with three callouts drawn out of it
  const calls: {txt: string; at: number; from: Pt; to: Pt; side: 'L' | 'R'}[] = [
    {txt: 'Cooked at home', at: FOOD.a + 0.4, from: [410, 220], to: [340, 150], side: 'L'},
    {txt: 'Same as her kids', at: FOOD.same, from: [680, 230], to: [748, 160], side: 'R'},
    {txt: 'No diet food', at: FOOD.same + 0.6, from: [420, 430], to: [340, 500], side: 'L'},
  ];
  return (
    <AbsoluteFill style={{opacity: vis}}>
      <Circle size={360} x={360} y={120} t={t} at={FOOD.a} />
      <svg width={1080} height={700} style={{position: 'absolute', left: 0, top: 0}}>
        {calls.map((c, i) => {
          const d = tween(t, c.at, 0.35, EASE_OUT);
          if (t < c.at) return null;
          return (
            <g key={i}>
              <line x1={c.from[0]} y1={c.from[1]} x2={lerp(d, c.from[0], c.to[0])} y2={lerp(d, c.from[1], c.to[1])} stroke={W} strokeWidth={10} strokeLinecap="round" />
              <line x1={c.from[0]} y1={c.from[1]} x2={lerp(d, c.from[0], c.to[0])} y2={lerp(d, c.from[1], c.to[1])} stroke={COACH_GREEN} strokeWidth={5} strokeLinecap="round" />
              <circle cx={c.from[0]} cy={c.from[1]} r={10} fill={COACH_GREEN} stroke={W} strokeWidth={4} />
            </g>
          );
        })}
      </svg>
      {calls.map((c, i) =>
        t < c.at + 0.2 ? null : (
          <div key={i} style={{position: 'absolute', top: c.to[1] - 34, ...(c.side === 'L' ? {right: 1080 - c.to[0] + 8} : {left: c.to[0] + 8}), padding: '12px 20px 14px', borderRadius: 999, background: W, boxShadow: SH, fontFamily: TIGHT, fontWeight: 800, fontSize: 34, color: INK, whiteSpace: 'nowrap', ...popStyle(t, c.at + 0.2, 0.5)}}>{c.txt}</div>
        ),
      )}
    </AbsoluteFill>
  );
};

// ---------- 9. Day 1 -> Day 15 ----------
const D15Opt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const vis = winOut(t, D15);
  if (!vis) return null;
  if (o === 'A') {
    // one frame, a green slider sweeps across from Day 1 to Day 15
    const s = tween(t, D15.a + 0.5, 1.2, EASE_IN_OUT);
    const split = lerp(s, 1, 0.5);
    const Wd = 440, Hd = 560;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 540 - Wd / 2, top: 60, width: Wd, height: Hd, borderRadius: 26, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, D15.a, 0.75)}}>
          <Img src={staticFile('varuna/d15_b.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%'}} />
          <div style={{position: 'absolute', inset: 0, clipPath: `inset(0 ${(1 - split) * 100}% 0 0)`}}>
            <Img src={staticFile('varuna/d15_a.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%'}} />
          </div>
          <div style={{position: 'absolute', left: split * Wd - 6, top: 0, width: 8, height: '100%', background: COACH_GREEN, boxShadow: '0 0 0 3px #fff'}} />
          <div style={{position: 'absolute', left: split * Wd - 30, top: Hd / 2 - 30, width: 52, height: 52, borderRadius: 99, background: COACH_GREEN, border: `5px solid ${W}`, boxSizing: 'border-box'}} />
        </div>
        <div style={{position: 'absolute', left: 540 + Wd / 2 - 40, top: 40}}><Pill t={t} at={D15.kg} text="−2.5 kg" green size={54} /></div>
      </AbsoluteFill>
    );
  }
  if (o === 'B') {
    // a calendar ticks off 15 days, then the photos
    const days = Math.floor(lerp(tween(t, D15.a + 0.2, 1.4, EASE_OUT), 0, 15));
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 50, top: 110, width: 450, ...CARD, padding: '22px 26px 26px', boxSizing: 'border-box', ...popStyle(t, D15.a, 0.8)}}>
          <div style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: INK, marginBottom: 12}}>Day <span style={{color: COACH_GREEN}}>{Math.max(1, days)}</span></div>
          <div style={{display: 'grid', gridTemplateColumns: 'repeat(5, 70px)', gap: 10}}>
            {Array.from({length: 15}, (_, i) => (
              <div key={i} style={{width: 70, height: 70, borderRadius: 14, background: i < days ? COACH_GREEN : '#F1F1F1', color: i < days ? W : '#9A9A9A', fontFamily: TIGHT, fontWeight: 800, fontSize: 30, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{i + 1}</div>
            ))}
          </div>
        </div>
        <div style={{position: 'absolute', left: 540, top: 70, width: 480, height: 480, borderRadius: 26, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, D15.a + 0.3, 0.75)}}>
          <Img src={staticFile('varuna/day15.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
        <div style={{position: 'absolute', left: 50 + 225, top: 470, translate: '-50% 0'}}><Pill t={t} at={D15.kg} text="−2.5 kg" green size={54} /></div>
      </AbsoluteFill>
    );
  }
  if (o === 'C') {
    // digital scale counting down beside the photos
    const v = lerp(tween(t, D15.kg - 0.1, 0.8, EASE_OUT), 0, 2.5);
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 60, top: 80, width: 500, height: 500, borderRadius: 26, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, D15.a, 0.75)}}>
          <Img src={staticFile('varuna/day15.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
        <div style={{position: 'absolute', left: 600, top: 150, width: 420, height: 360, borderRadius: 40, background: '#F2F2F2', boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', ...popStyle(t, D15.a + 0.25, 0.75)}}>
          <div style={{width: 340, height: 170, borderRadius: 18, background: '#0E1A12', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10, boxShadow: 'inset 0 0 20px rgba(0,0,0,0.8)'}}>
            <span style={{fontFamily: ANTON, fontSize: 110, color: '#4BF07A', textShadow: '0 0 18px rgba(75,240,122,0.7)', lineHeight: 1}}>−{v.toFixed(1)}</span>
            <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: '#4BF07A', marginTop: 40}}>kg</span>
          </div>
          <div style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 34, color: '#6E6E6E', marginTop: 22}}>in 15 days</div>
        </div>
      </AbsoluteFill>
    );
  }
  // D: progress bar "Day 15 of 90" over the photos
  const fill = tween(t, D15.a + 0.3, 0.9, EASE_OUT) * (15 / 90);
  return (
    <AbsoluteFill style={{opacity: vis}}>
      <div style={{position: 'absolute', left: 120, top: 60, width: 840, ...popStyle(t, D15.a, 0.85)}}>
        <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: TIGHT, fontWeight: 800, fontSize: 36, color: INK, marginBottom: 10, textShadow: '0 1px 0 rgba(255,255,255,0.6)'}}>
          <span>Day <span style={{color: COACH_GREEN}}>15</span> of 90</span>
          {t >= D15.kg - 0.02 ? <span style={{color: COACH_GREEN, ...popStyle(t, D15.kg, 0.5)}}>−2.5 kg</span> : null}
        </div>
        <div style={{height: 26, borderRadius: 99, background: 'rgba(255,255,255,0.9)', boxShadow: SH, overflow: 'hidden'}}>
          <div style={{width: `${fill * 100}%`, height: '100%', borderRadius: 99, background: COACH_GREEN}} />
        </div>
      </div>
      <div style={{position: 'absolute', left: 300, top: 160, width: 480, height: 460, borderRadius: 26, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 24px 50px -18px rgba(0,0,0,0.55)', ...popStyle(t, D15.a + 0.2, 0.75)}}>
        <Img src={staticFile('varuna/day15.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 50%'}} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- 10. Before / after (full screen) ----------
const WAIST = [42, 42, 40, 39.5, 36, 35.25, 35];
const BAOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (t < BA.a - 0.02 || t > BA.b + 0.3) return null;
  const vis = 1 - tween(t, BA.b, 0.28, EASE_IN);
  const dim = <AbsoluteFill style={{background: 'rgba(8,8,10,0.55)', opacity: tween(t, BA.a, 0.3, EASE_OUT)}} />;
  const photo = (src: string, at: number, x: number, y: number, w: number, h: number, extra?: React.CSSProperties) =>
    t < at - 0.02 ? null : (
      <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 26, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 26px 50px -16px rgba(0,0,0,0.7)', ...popStyle(t, at, 0.6), ...extra}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 60%'}} />
      </div>
    );
  const kg = (size: number) => {
    const k = t >= BA.kg - 0.02 ? popAt(t, BA.kg) : 0;
    return k > 0 ? <span style={{fontFamily: ANTON, fontSize: size, lineHeight: 1, color: W, textShadow: '0 6px 20px rgba(0,0,0,0.55)', display: 'inline-block', scale: `${lerp(Math.min(1.08, k), 0.5, 1)}`, opacity: Math.min(1, k * 3)}}>−7 kg</span> : null;
  };
  if (o === 'A') {
    // one big frame, a green slider sweeps from before to after
    const s = tween(t, BA.p2, 1.0, EASE_IN_OUT);
    const split = lerp(s, 1, 0.5);
    const Wd = 760, Hd = 1080;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        {dim}
        <div style={{position: 'absolute', left: 540 - Wd / 2, top: 160, width: Wd, height: Hd, borderRadius: 30, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 30px 60px -20px rgba(0,0,0,0.7)', ...popStyle(t, BA.a + 0.05, 0.7)}}>
          <Img src={staticFile('varuna/ba_after.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 20%'}} />
          <div style={{position: 'absolute', inset: 0, clipPath: `inset(0 ${(1 - split) * 100}% 0 0)`}}>
            <Img src={staticFile('varuna/ba_before.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 20%'}} />
          </div>
          <div style={{position: 'absolute', left: split * Wd - 6, top: 0, width: 10, height: '100%', background: COACH_GREEN, boxShadow: '0 0 0 3px #fff'}} />
          <div style={{position: 'absolute', left: split * Wd - 38, top: Hd / 2 - 38, width: 66, height: 66, borderRadius: 99, background: COACH_GREEN, border: `6px solid ${W}`, boxSizing: 'border-box'}} />
        </div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 70, display: 'flex', justifyContent: 'center'}}><Pill t={t} at={BA.days} text="90 days" green size={46} /></div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 1262, display: 'flex', justifyContent: 'center'}}>{kg(140)}</div>
      </AbsoluteFill>
    );
  }
  if (o === 'B') {
    // counter: the number ticks down while a 90-day track fills
    const v = lerp(tween(t, BA.days, Math.max(0.6, BA.kg + 0.4 - BA.days), EASE_OUT), 0, 7);
    const track = tween(t, BA.a + 0.3, Math.max(0.6, BA.kg - BA.a), EASE_OUT);
    return (
      <AbsoluteFill style={{opacity: vis}}>
        {dim}
        {photo('varuna/ba_before.jpg', BA.a + 0.05, 110, 130, 410, 780)}
        {photo('varuna/ba_after.jpg', BA.p2, 560, 130, 410, 780)}
        <div style={{position: 'absolute', left: 0, right: 0, top: 950, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 16, opacity: tween(t, BA.days, 0.3)}}>
          <span style={{fontFamily: ANTON, fontSize: 190, lineHeight: 1, color: W, textShadow: '0 6px 20px rgba(0,0,0,0.55)'}}>−{v.toFixed(1)}</span>
          <span style={{fontFamily: ANTON, fontSize: 90, lineHeight: 1, color: GREEN}}>kg</span>
        </div>
        <div style={{position: 'absolute', left: 140, top: 1190, width: 800}}>
          <div style={{height: 16, borderRadius: 99, background: 'rgba(255,255,255,0.2)'}}>
            <div style={{width: `${track * 100}%`, height: 16, borderRadius: 99, background: COACH_GREEN, position: 'relative'}}>
              <div style={{position: 'absolute', right: -16, top: -8, width: 32, height: 32, borderRadius: 99, background: W, border: `6px solid ${COACH_GREEN}`, boxSizing: 'border-box'}} />
            </div>
          </div>
          <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 16, fontFamily: TIGHT, fontWeight: 700, fontSize: 32, color: 'rgba(255,255,255,0.8)'}}>
            <span>Day 1</span>
            <span>Day 90</span>
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  if (o === 'C') {
    // huge outlined "90 DAYS" behind, before dimmed, after bright and in front, -7 kg seal
    const big = tween(t, BA.days - 0.05, 0.5, EASE_OUT);
    const seal = t >= BA.kg - 0.02 ? popAt(t, BA.kg) : 0;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        {dim}
        <div style={{position: 'absolute', left: 0, right: 0, top: 110, textAlign: 'center', fontFamily: ANTON, fontSize: 250, lineHeight: 1, color: 'transparent', WebkitTextStroke: `5px ${GREEN}`, letterSpacing: 4, opacity: big, scale: `${lerp(big, 1.15, 1)}`}}>90 DAYS</div>
        {photo('varuna/ba_before.jpg', BA.a + 0.05, 80, 380, 420, 800, {filter: 'grayscale(0.85) brightness(0.8)'})}
        {photo('varuna/ba_after.jpg', BA.p2, 520, 330, 480, 900)}
        {seal > 0 ? (
          <div style={{position: 'absolute', left: 820, top: 1090, width: 220, height: 220, borderRadius: 999, background: COACH_GREEN, border: `8px solid ${W}`, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: SH,
            scale: `${lerp(Math.min(1.08, seal), 0.3, 1)}`, opacity: Math.min(1, seal * 3)}}>
            <span style={{fontFamily: ANTON, fontSize: 70, color: W, lineHeight: 1}}>−7 kg</span>
          </div>
        ) : null}
      </AbsoluteFill>
    );
  }
  // D: photos on top, her real waist chart drawing underneath
  const draw = tween(t, BA.days, Math.max(0.8, BA.kg + 0.3 - BA.days), EASE_OUT);
  const cw = 760, ch = 230, x0 = 70, y0 = 90;
  const pts = WAIST.map((v, i) => [x0 + (i / (WAIST.length - 1)) * cw, y0 + ((42 - v) / 7) * ch] as Pt);
  const path = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ');
  const shown = Math.floor(draw * (WAIST.length - 1) + 0.001);
  return (
    <AbsoluteFill style={{opacity: vis}}>
      {dim}
      {photo('varuna/ba_before.jpg', BA.a + 0.05, 170, 110, 350, 640)}
      {photo('varuna/ba_after.jpg', BA.p2, 560, 110, 350, 640)}
      <div style={{position: 'absolute', left: 0, right: 0, top: 715, display: 'flex', justifyContent: 'center'}}>
        {t >= BA.kg - 0.02 ? <Pill t={t} at={BA.kg} text="−7 kg" green size={60} /> : null}
      </div>
      <div style={{position: 'absolute', left: 90, top: 840, width: 900, height: 420, borderRadius: 30, background: 'rgba(255,255,255,0.97)', boxShadow: '0 24px 50px -18px rgba(0,0,0,0.6)', ...popStyle(t, BA.days - 0.1, 0.85)}}>
        <div style={{position: 'absolute', left: 40, top: 26, fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: INK}}>Waist</div>
        <div style={{position: 'absolute', right: 40, top: 26, fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: COACH_GREEN}}>42 → 35 in</div>
        <svg width={900} height={420} style={{position: 'absolute', left: 0, top: 0}}>
          <path d={`${path} L ${x0 + cw} ${y0 + ch + 40} L ${x0} ${y0 + ch + 40} Z`} fill="rgba(20,184,58,0.12)" style={{clipPath: `inset(0 ${(1 - draw) * 100}% 0 0)`}} />
          <path d={path} fill="none" stroke={COACH_GREEN} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          {pts.slice(0, shown + 1).map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={11} fill={W} stroke={COACH_GREEN} strokeWidth={6} />)}
        </svg>
      </div>
    </AbsoluteFill>
  );
};

export type VarunaOpts = {layer?: 'all' | 'behind' | 'front' | 'top'; opt?: Opt};
export const VarunaReel: React.FC<VarunaOpts> = ({layer = 'all', opt = 'A'}) => {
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
      <DayOpt t={t} o={opt} />
      <TodoOpt t={t} o={opt} />
      <BhavikaTag t={t} />
      <FoodOpt t={t} o={opt} />
      <GymClip t={t} />
      <D15Opt t={t} o={opt} />
      <BAOpt t={t} o={opt} />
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
