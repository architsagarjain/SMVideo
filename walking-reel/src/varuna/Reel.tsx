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
const LP_SHADOW = '0 2px 14px rgba(0,0,0,0.85), 0 0 6px rgba(0,0,0,0.75), 0 0 2px rgba(0,0,0,0.9)';
const LP_GREEN: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #B8FFCB 0%, #4BE77A 42%, #13B13E 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const LP_GREEN_DEEP: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #7CF5A0 0%, #2FD862 45%, #0E9C36 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const clean = (x: string) => x.replace(/[,.]$/, '');
const wIn = (t: number, at: number, d = 0.3) => tween(t, at - 0.05, d, EASE_OUT);
const LpSmall: React.FC<{t: number; at: number; text: string; size: number; color?: string; shadow?: boolean}> = ({t, at, text, size, color = W, shadow = true}) => {
  const p = wIn(t, at);
  return (
    <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: size, color, lineHeight: 1.1, letterSpacing: -0.5, whiteSpace: 'nowrap', display: 'inline-block', textShadow: shadow ? LP_SHADOW : undefined,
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
// "2.5 kilos" is already on screen as the green -2.5 kg pill
const HIDE = [20];
const LpSubs: React.FC<{t: number; where: 'behind' | 'top'}> = ({t, where}) => {
  if (t >= COACH.at - 0.1 || inWin(t, TEST, 0.0)) return null;
  const n = chunkAt(t);
  if (n < SUB_FROM) return null;
  const c = P.chunks[n];
  const next = P.chunks[n + 1]?.times[0] ?? c.e + 0.5;
  const out = 1 - tween(t, next - 0.13, 0.1, EASE_IN);
  // a line said just before the testimonial is gone by the time the call fills the screen
  const outT = c.e <= TEST.a + 0.01 ? 1 - tween(t, TEST.a - 0.14, 0.1, EASE_IN) : 1;
  // a line keeps the look of the screen it started on, and leaves together with that screen
  const home = [...SCENES, GYM, BA].find((w) => c.times[0] >= w.a - 0.15 && c.times[0] < w.b);
  const outS = home ? 1 - tween(t, home.b, 0.22, EASE_IN) : 1;
  if (out * outT * outS <= 0 || HIDE.includes(n)) return null;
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
  if (home && home !== BA) {
    // over a full-screen screen or the gym B-roll: one plain white line, the screen carries the big type
    if (where !== 'top') return null;
    return (
      <div style={{position: 'absolute', left: 70, right: 70, top: home === GYM ? 1600 : 1530, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 14, opacity: out * outT * outS}}>
        {c.toks.map((w, i) => <LpSmall key={i} t={t} at={at(i)} text={w} size={48} />)}
      </div>
    );
  }
  const overlay = home === BA;
  const size = Math.min(overlay ? 96 : 112, 900 / Math.max(4, keyText.length * 0.72));
  const small = key.length ? 44 : 50;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: overlay ? 1620 : 1290, display: 'flex', justifyContent: 'center', opacity: out * outT * outS}}>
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
          <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: key.length && post.length > 1 ? 'flex-end' : 'center', columnGap: 14, paddingRight: key.length && post.length > 1 ? size * 0.05 : 0}}>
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
  const o = fadeWin(t, GYM, 0.18, 0.25);
  const k = tween(t, GYM.a, 0.5, EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: o, background: '#000'}}>
      <Sequence from={Math.round(GYM.a * FPS)} layout="none">
        <AbsoluteFill style={{scale: `${lerp(k, 1.06, 1)}`}}>
          <OffthreadVideo src={staticFile('varuna/gym.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
      </Sequence>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 70%, rgba(0,0,0,0.6) 100%)'}} />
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
// Full-screen scenes for screens 3, 4, 7, 9 and 10, in the landing video's look: dark moving grid, green glow,
// depth and motion. Two designs each, picked with the `opt` prop (A / B).
// ------------------------------------------------------------------------------------------------
export type Opt = 'A' | 'B' | 'C' | 'D';
const G1 = '#3BE06A';
const G2 = '#13B13E';
const GLOW = 'drop-shadow(0 0 22px rgba(46,214,96,0.35)) drop-shadow(0 6px 16px rgba(0,0,0,0.55))';
const GTEXT: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #B8FFCB 0%, #4BE77A 42%, #13B13E 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const SCENES = [DAY, TODO, FOOD, D15];
const mix = (a: string, b: string, p: number) => {
  const h = (s: string) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
  const x = h(a), y = h(b);
  return `rgb(${x.map((v, i) => Math.round(lerp(clamp(p), v, y[i]))).join(',')})`;
};

const ease = (t: number, at: number, d: number) => tween(t, at, d, EASE_OUT);
const blurIn = (p: number, px = 26): React.CSSProperties => ({opacity: p, translate: `0 ${(1 - p) * px}px`, filter: p < 1 ? `blur(${(1 - p) * 12}px)` : undefined});

/** Dark grid scene that fades over her, holds, and fades out (same background as the landing video). */
const Scene: React.FC<{t: number; w: {a: number; b: number}; sky?: string; children: React.ReactNode}> = ({t, w, sky, children}) => {
  if (t < w.a - 0.02 || t > w.b + 0.32) return null;
  const k = ease(t, w.a, 0.4);
  const o = Math.min(tween(t, w.a, 0.22, EASE_OUT), 1 - tween(t, w.b, 0.3, EASE_IN));
  return (
    <AbsoluteFill style={{opacity: o, background: sky ?? '#030806'}}>
      {sky ? null : (
        <>
          <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(59,224,106,0.09) 2px, transparent 2px), linear-gradient(90deg, rgba(59,224,106,0.09) 2px, transparent 2px)',
            backgroundSize: '96px 96px', backgroundPosition: `0 ${-t * 14}px`, maskImage: 'radial-gradient(ellipse 80% 60% at 50% 45%, #000 20%, transparent 85%)'}} />
          <AbsoluteFill style={{background: 'radial-gradient(circle 640px at 50% 44%, rgba(59,224,106,0.16), rgba(0,0,0,0))', scale: `${lerp(k, 1.15, 1)}`}} />
        </>
      )}
      <AbsoluteFill style={{scale: `${lerp(k, 1.05, 1)}`}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
const Big: React.FC<{t: number; at: number; text: string; size: number; style?: React.CSSProperties}> = ({t, at, text, size, style}) => {
  const p = ease(t, at - 0.05, 0.42);
  if (p <= 0) return null;
  return (
    <div style={{filter: GLOW, ...style}}>
      <div style={{fontFamily: MONT, fontWeight: 900, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 0.95, whiteSpace: 'nowrap', textAlign: 'center', ...GTEXT,
        opacity: p, translate: `0 ${(1 - p) * size * 0.25}px`, scale: `${lerp(p, 1.12, 1)}`, filter: p < 1 ? `blur(${(1 - p) * 16}px)` : undefined}}>{text}</div>
    </div>
  );
};
const Small: React.FC<{t: number; at: number; text: string; size?: number; color?: string; style?: React.CSSProperties}> = ({t, at, text, size = 46, color = W, style}) => {
  const p = ease(t, at - 0.05, 0.35);
  if (p <= 0) return null;
  return <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: size, color, lineHeight: 1.1, textAlign: 'center', whiteSpace: 'nowrap', textShadow: LP_SHADOW, ...blurIn(p, 14), ...style}}>{text}</div>;
};
const GreenPill: React.FC<{t: number; at: number; text: string; size?: number}> = ({t, at, text, size = 56}) => {
  if (t < at - 0.02) return null;
  const k = popAt(t, at);
  return (
    <div style={{padding: `${size * 0.22}px ${size * 0.6}px ${size * 0.26}px`, borderRadius: 999, background: `linear-gradient(180deg, ${G1}, ${G2})`, color: W, fontFamily: MONT, fontWeight: 900, fontSize: size, lineHeight: 1, whiteSpace: 'nowrap',
      boxShadow: '0 0 40px rgba(59,224,106,0.55), 0 16px 30px -12px rgba(0,0,0,0.7)', scale: `${lerp(Math.min(1.08, k), 0.4, 1)}`, opacity: Math.min(1, k * 3)}}>{text}</div>
  );
};
/** 3D entrance: swings in from the side out of depth, then floats (as the landing video's props do). */
const In3D: React.FC<{t: number; at: number; from?: 'left' | 'right'; children: React.ReactNode}> = ({t, at, from = 'left', children}) => {
  const p = tween(t, at - 0.05, 0.7, EASE_OUT);
  if (p <= 0) return null;
  const dir = from === 'left' ? -1 : 1;
  const idle = t - at;
  return (
    <div style={{perspective: 1400}}>
      <div style={{opacity: Math.min(1, p * 1.6), transform: `translateX(${dir * (1 - p) * 300}px) translateY(${Math.sin(idle * 1.8) * 8}px) rotateY(${dir * (1 - p) * -70 + Math.sin(idle * 1.2) * 5}deg) scale(${lerp(p, 0.6, 1)})`,
        filter: p < 1 ? `blur(${(1 - p) * 10}px)` : undefined}}>{children}</div>
    </div>
  );
};
const SKIN = ['#F2C7A5', '#E0A982', '#C68A62', '#9C6644', '#F5D4B8', '#B97B56'];
const HAIR = ['#2B1B14', '#4A2E1F', '#16110E', '#6B4428', '#2E2018', '#3B2417'];
const Person: React.FC<{size: number; i: number}> = ({size, i}) => (
  <svg width={size} height={size} viewBox="0 0 64 64" style={{display: 'block'}}>
    <defs><clipPath id={`vpc${i}`}><circle cx="32" cy="32" r="30" /></clipPath></defs>
    <circle cx="32" cy="32" r="31" fill="rgba(255,255,255,0.92)" />
    <g clipPath={`url(#vpc${i})`}>
      <rect x="0" y="0" width="64" height="64" fill={['#123A22', '#0F2E1C', '#1A4A2C'][i % 3]} />
      <path d="M14 30c0-14 8-20 18-20s18 6 18 20v14H14z" fill={HAIR[i % 6]} />
      <circle cx="32" cy="29" r="10.5" fill={SKIN[i % 6]} />
      <path d="M10 66c1-13 10-20 22-20s21 7 22 20z" fill={['#3BE06A', '#F4F4F4', '#13B13E', '#A8E6BF'][i % 4]} />
    </g>
  </svg>
);
const RoundPic: React.FC<{src: string; size: number; pos?: string; ring?: number}> = ({src, size, pos = '50% 50%', ring = 8}) => (
  <div style={{width: size, height: size, borderRadius: 999, padding: ring, background: `linear-gradient(180deg, ${G1}, ${G2})`, boxShadow: '0 0 60px rgba(59,224,106,0.45)', boxSizing: 'border-box'}}>
    <Img src={staticFile(src)} style={{width: size - ring * 2, height: size - ring * 2, borderRadius: 999, objectFit: 'cover', objectPosition: pos, display: 'block'}} />
  </div>
);
const at = (x: number, y: number, children: React.ReactNode, key?: React.Key) => (
  <div key={key} style={{position: 'absolute', left: x, top: y, translate: '-50% -50%'}}>{children}</div>
);

// ---------- 3. Her day ----------
const DayOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (o === 'A') {
    // her 24 hours as a glowing ring: the kids arc fills, then the work arc closes the day
    const cx = 540, cy = 880, R = 330, SW = 74, C = 2 * Math.PI * R;
    const arc = (h0: number, h1: number, p: number, col: string) => (
      <circle cx={cx} cy={cy} r={R} fill="none" stroke={col} strokeWidth={SW} strokeLinecap="butt" strokeDasharray={`${C * ((h1 - h0) / 24) * p} ${C}`} strokeDashoffset={-C * (h0 / 24)}
        transform={`rotate(-90 ${cx} ${cy})`} style={{filter: `drop-shadow(0 0 18px ${col})`}} />
    );
    const kp = ease(t, DAY.kids - 0.45, 0.8), wp = ease(t, DAY.work - 0.45, 0.8);
    const pt = (h: number, r: number) => {
      const a = (h / 24) * Math.PI * 2 - Math.PI / 2;
      return [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
    };
    const swap = ease(t, DAY.work - 0.05, 0.35);
    return (
      <Scene t={t} w={DAY}>
        {at(540, 300, <Small t={t} at={DAY.a + 0.1} text="Her 24 hours" size={50} color="rgba(255,255,255,0.75)" />)}
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: ease(t, DAY.a, 0.4)}}>
          <circle cx={cx} cy={cy} r={R} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={SW} />
          {Array.from({length: 24}, (_, h) => {
            const [x1, y1] = pt(h, R + SW / 2 + 10), [x2, y2] = pt(h, R + SW / 2 + (h % 6 ? 22 : 36));
            return <line key={h} x1={x1} y1={y1} x2={x2} y2={y2} stroke="rgba(255,255,255,0.35)" strokeWidth={h % 6 ? 3 : 5} strokeLinecap="round" />;
          })}
          {arc(6, 15, kp, '#FFB547')}
          {arc(15, 24, wp, G1)}
        </svg>
        {[[0, '12 AM'], [6, '6 AM'], [12, '12 PM'], [18, '6 PM']].map(([h, l]) => {
          const [x, y] = pt(h as number, R + 92);
          return at(x, y, <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 30, color: 'rgba(255,255,255,0.55)', opacity: ease(t, DAY.a + 0.2, 0.4)}}>{l}</span>, String(l));
        })}
        {(() => { const [x, y] = pt(10.5, R + 4); return at(x, y, <In3D t={t} at={DAY.kids - 0.1} from="right"><Emoji name="child" size={130} /></In3D>); })()}
        {(() => { const [x, y] = pt(19.5, R + 4); return at(x, y, <In3D t={t} at={DAY.work - 0.1} from="left"><Emoji name="womanlaptop" size={130} /></In3D>); })()}
        <div style={{position: 'absolute', left: 0, right: 0, top: cy - 105, height: 210, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{position: 'absolute', opacity: 1 - swap, translate: `0 ${-swap * 40}px`}}><Big t={t} at={DAY.kids} text="Kids" size={170} /></div>
          <div style={{position: 'absolute'}}><Big t={t} at={DAY.work} text="Work" size={170} /></div>
        </div>
      </Scene>
    );
  }
  // B: sunrise to night. The sky turns, the sun sinks, the moon rises; the big word swaps from KIDS to WORK
  const n = ease(t, DAY.work - 0.5, 0.7);
  const rise = ease(t, DAY.a, 1.0);
  const sky = `linear-gradient(180deg, ${mix('#120B24', '#01030A', n)} 0%, ${mix('#5B2B55', '#06102A', n)} 45%, ${mix('#FF8F4D', '#0E1E48', n)} 100%)`;
  const swap = ease(t, DAY.work - 0.05, 0.35);
  return (
    <Scene t={t} w={DAY} sky={sky}>
      {Array.from({length: 40}, (_, i) => (
        <div key={i} style={{position: 'absolute', left: (i * 263) % 1060 + 10, top: (i * 151) % 1100 + 60, width: i % 4 ? 4 : 7, height: i % 4 ? 4 : 7, borderRadius: 9, background: W, opacity: n * (0.4 + ((i * 7) % 6) / 10)}} />
      ))}
      <div style={{position: 'absolute', left: 540 - 190, top: lerp(rise, 1500, 1060) + n * 700, width: 380, height: 380, borderRadius: 999, background: 'radial-gradient(circle at 50% 45%, #FFF3B0, #FFC23F 55%, #FF8A2A)', boxShadow: '0 0 160px 60px rgba(255,170,60,0.55)', opacity: 1 - n}} />
      <div style={{position: 'absolute', left: 540 - 150, top: lerp(n, 1700, 1080), width: 300, height: 300, borderRadius: 999, background: 'radial-gradient(circle at 40% 40%, #FFFFFF, #E8E4D6 60%, #BDB7A4)', boxShadow: '0 0 120px 30px rgba(230,236,255,0.35)', opacity: n}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1460, height: 460, background: 'linear-gradient(180deg, rgba(3,8,6,0), #030806 60%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 380, height: 420, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{position: 'absolute', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, opacity: 1 - swap, translate: `0 ${-swap * 50}px`}}>
          <Big t={t} at={DAY.kids} text="KIDS" size={260} />
        </div>
        <div style={{position: 'absolute', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
          <Big t={t} at={DAY.work} text="WORK" size={260} />
        </div>
      </div>
    </Scene>
  );
};

// ---------- 4. Her list ----------
const TASKS = ['School run', 'Client calls', 'Homework', 'Groceries', 'Meetings', 'Dinner for 5', 'Emails', 'Bedtime', 'Invoices'];
const TodoOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const lastIn = ease(t, TODO.last, 0.5);
  if (o === 'A') {
    // her to-do list rushes at the camera, task after task; "Her health" sits far away at the end of the tunnel
    const cx = 540, cy = 860;
    return (
      <Scene t={t} w={TODO}>
        {at(540, 300, <Small t={t} at={TODO.a + 0.05} text="Her to-do list" size={50} color="rgba(255,255,255,0.75)" />)}
        {lastIn > 0 ? at(cx, cy, (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16, ...blurIn(lastIn, 0), scale: `${lerp(lastIn, 0.4, 0.75)}`}}>
            <div style={{padding: '20px 40px 22px', borderRadius: 999, border: '3px dashed rgba(255,255,255,0.4)', fontFamily: TIGHT, fontWeight: 800, fontSize: 64, color: 'rgba(255,255,255,0.55)', whiteSpace: 'nowrap'}}>Her health</div>
            <div style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: '#FF5A5A', letterSpacing: 4}}>ALWAYS LAST</div>
          </div>
        )) : null}
        {TASKS.map((txt, i) => {
          const t0 = TODO.a + 0.05 + i * 0.17;
          const p = (t - t0) / 1.05;
          if (p <= 0 || p >= 1) return null;
          const a = i * 2.39996 - 0.6;
          const s = 0.34 + p * p * 1.9;
          const r = 40 + p * p * 700;
          const o2 = Math.min(1, p * 5) * (1 - clamp((p - 0.78) / 0.22));
          return at(cx + Math.cos(a) * r, cy + Math.sin(a) * r * 1.25, (
            <div style={{scale: `${s}`, opacity: o2, display: 'flex', alignItems: 'center', gap: 16, padding: '18px 32px 20px', borderRadius: 999, background: 'rgba(255,255,255,0.1)', border: '2px solid rgba(255,255,255,0.28)',
              boxShadow: '0 0 30px rgba(59,224,106,0.2)', fontFamily: TIGHT, fontWeight: 800, fontSize: 52, color: W, whiteSpace: 'nowrap', filter: p > 0.75 ? `blur(${(p - 0.75) * 24}px)` : undefined}}>
              <span style={{width: 22, height: 22, borderRadius: 99, background: G1, boxShadow: `0 0 14px ${G1}`}} />
              {txt}
            </div>
          ), i);
        })}
      </Scene>
    );
  }
  // B: everything orbits her; "Her health" is on the outermost ring, drifting away
  const cx = 540, cy = 860, rot = (t - TODO.a) * 0.35;
  const items = TASKS.slice(0, 6).map((txt, i) => {
    const a = (i / 6) * Math.PI * 2 + rot - Math.PI / 2;
    return {txt, x: cx + Math.cos(a) * 330, y: cy + Math.sin(a) * 330, at: TODO.a + 0.25 + i * 0.22};
  });
  const ha = 2.25 - rot * 0.15, hr = lerp(lastIn, 400, 470);
  const hx = cx + Math.cos(ha) * hr, hy = cy + Math.sin(ha) * hr;
  return (
    <Scene t={t} w={TODO}>
      {at(540, 300, <Small t={t} at={TODO.a + 0.05} text="Her life, every day" size={50} color="rgba(255,255,255,0.75)" />)}
      {[330, 480].map((r) => <div key={r} style={{position: 'absolute', left: cx - r, top: cy - r, width: r * 2, height: r * 2, borderRadius: 999, border: '2px dashed rgba(59,224,106,0.22)', opacity: ease(t, TODO.a, 0.5)}} />)}
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        {items.map((it, i) => {
          const p = ease(t, it.at, 0.4);
          return p > 0 ? <line key={i} x1={cx} y1={cy} x2={lerp(p, cx, it.x)} y2={lerp(p, cy, it.y)} stroke={G1} strokeWidth={3} strokeOpacity={0.6} /> : null;
        })}
        {lastIn > 0 ? <line x1={cx} y1={cy} x2={hx} y2={hy} stroke="rgba(255,255,255,0.35)" strokeWidth={3} strokeDasharray="8 12" opacity={lastIn} /> : null}
      </svg>
      {at(cx, cy, <div style={{scale: `${Math.max(0.01, popAt(t, TODO.a + 0.05))}`}}><RoundPic src="varuna/hook_after.jpg" size={250} pos="50% 12%" /></div>)}
      {items.map((it, i) =>
        t < it.at ? null : at(it.x, it.y, (
          <div style={{padding: '14px 26px 16px', borderRadius: 999, background: W, fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: INK, whiteSpace: 'nowrap', boxShadow: '0 0 30px rgba(59,224,106,0.35)', scale: `${Math.min(1.06, popAt(t, it.at))}`}}>{it.txt}</div>
        ), i),
      )}
      {lastIn > 0 ? at(hx, hy, (
        <div style={{padding: '14px 26px 16px', borderRadius: 999, border: '3px dashed rgba(255,255,255,0.5)', fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: 'rgba(255,255,255,0.6)', whiteSpace: 'nowrap', opacity: lerp(lastIn, 0, 0.85)}}>Her health</div>
      )) : null}
    </Scene>
  );
};

// ---------- 7. Home-cooked food ----------
const PLATE = 'varuna/food.jpg';
const FoodOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const fam = [0, 1, 2, 3, 4];
  if (o === 'A') {
    // her plate in the middle, the whole family linked to it: one meal for everyone
    const cx = 540, cy = 900, R = 370;
    const pos = fam.map((i) => {
      const a = (i / 5) * Math.PI * 2 - Math.PI / 2 + 0.63;
      return [cx + Math.cos(a) * R, cy + Math.sin(a) * R];
    });
    const spin = (t - FOOD.a) * 6;
    return (
      <Scene t={t} w={FOOD}>
        {at(540, 360, <Big t={t} at={FOOD.a + 0.05} text="Home-cooked" size={140} />)}
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          {pos.map(([x, y], i) => {
            const p = ease(t, FOOD.same + i * 0.12, 0.4);
            return p > 0 ? <line key={i} x1={cx} y1={cy} x2={lerp(p, cx, x)} y2={lerp(p, cy, y)} stroke={G1} strokeWidth={4} strokeOpacity={0.7} style={{filter: `drop-shadow(0 0 8px ${G1})`}} /> : null;
          })}
        </svg>
        {at(cx, cy, <div style={{scale: `${Math.max(0.01, Math.min(1.04, popAt(t, FOOD.a + 0.1)))}`, rotate: `${spin}deg`}}><RoundPic src={PLATE} size={420} ring={10} /></div>)}
        {pos.map(([x, y], i) => (t < FOOD.same + i * 0.12 + 0.15 ? null : at(x, y, <div style={{scale: `${Math.min(1.06, popAt(t, FOOD.same + i * 0.12 + 0.15))}`, filter: 'drop-shadow(0 0 18px rgba(59,224,106,0.5))'}}><Person size={140} i={i} /></div>, i)))}
      </Scene>
    );
  }
  // B: her plate spins large behind giant HOME-COOKED type, the family lines up under it
  const pp = ease(t, FOOD.a, 0.6);
  return (
    <Scene t={t} w={FOOD}>
      {at(540, 760, <div style={{scale: `${lerp(pp, 1.3, 1)}`, opacity: pp, rotate: `${(t - FOOD.a) * 9}deg`}}><RoundPic src={PLATE} size={640} ring={12} /></div>)}
      {at(540, 760, <div style={{width: 640, height: 640, borderRadius: 999, background: 'radial-gradient(circle, rgba(3,8,6,0.15), rgba(3,8,6,0.55))', opacity: pp}} />)}
      {at(540, 600, <Big t={t} at={FOOD.a + 0.1} text="HOME" size={250} />)}
      {at(540, 880, <Big t={t} at={FOOD.a + 0.35} text="COOKED" size={190} />)}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1180, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 26}}>
        {fam.map((i) => (
          <div key={i} style={{scale: `${Math.min(1.06, t < FOOD.same + i * 0.1 ? 0 : popAt(t, FOOD.same + i * 0.1))}`, filter: 'drop-shadow(0 0 16px rgba(59,224,106,0.5))'}}><Person size={130} i={i} /></div>
        ))}
      </div>
    </Scene>
  );
};

// ---------- 7. Home-cooked: five more designs (foodOpt 1-5) ----------
export type FoodPick = 0 | 1 | 2 | 3 | 4 | 5;
const plateIn = (t: number, at0: number) => (t < at0 ? 0 : Math.min(1.05, popAt(t, at0)));
const FoodNew: React.FC<{t: number; o: FoodPick}> = ({t, o}) => {
  const w = FOOD;
  if (o === 1) {
    // a family table seen from above: the same plate lands at every seat, hers glows
    const cx = 540, cy = 930, R = 300;
    const seats = [0, 1, 2, 3, 4].map((i) => {
      const a = (i / 5) * Math.PI * 2 - Math.PI / 2;
      return [cx + Math.cos(a) * R, cy + Math.sin(a) * R];
    });
    return (
      <Scene t={t} w={w}>
        {at(540, 330, <Big t={t} at={w.a + 0.05} text="Home-cooked" size={140} />)}
        {at(cx, cy, <div style={{width: 820, height: 820, borderRadius: 999, background: 'radial-gradient(circle at 50% 40%, #3A2A1E, #1C130D 70%)', border: '6px solid rgba(255,255,255,0.12)', boxShadow: '0 0 80px rgba(59,224,106,0.18), inset 0 0 60px rgba(0,0,0,0.6)', scale: `${lerp(ease(t, w.a, 0.5), 0.85, 1)}`, opacity: ease(t, w.a, 0.4)}} />)}
        {seats.map(([x, y], i) => {
          const at0 = i === 0 ? w.a + 0.25 : w.same + (i - 1) * 0.22;
          return at(x, y, <div style={{scale: `${plateIn(t, at0)}`, filter: i === 0 ? 'drop-shadow(0 0 30px rgba(59,224,106,0.7))' : 'drop-shadow(0 10px 20px rgba(0,0,0,0.6))'}}><RoundPic src={PLATE} size={i === 0 ? 250 : 210} ring={i === 0 ? 9 : 4} /></div>, i);
        })}
      </Scene>
    );
  }
  if (o === 2) {
    // her plate fills the screen, giant HOME / COOKED slam in over it
    const k = ease(t, w.a, 0.5);
    return (
      <Scene t={t} w={w} sky="#000">
        <AbsoluteFill style={{scale: `${lerp(clamp((t - w.a) / 3), 1.12, 1.0)}`}}>
          <Img src={staticFile(PLATE)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
        <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(0,0,0,${0.55 * k}) 0%, rgba(0,0,0,${0.25 * k}) 45%, rgba(0,0,0,0.8) 82%)`}} />
        {/* one block, both words the same size, centred on the screen */}
        {at(540, 960, <div style={{width: 1200, height: 900, borderRadius: 999, background: 'radial-gradient(closest-side, rgba(0,0,0,0.5), rgba(0,0,0,0))', opacity: k}} />)}
        <div style={{position: 'absolute', left: 0, right: 0, top: 960 - 205, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
          <Big t={t} at={w.a + 0.1} text="HOME" size={205} />
          <Big t={t} at={w.a + 0.35} text="COOKED" size={205} />
        </div>
      </Scene>
    );
  }
  if (o === 3) {
    // the usual diet plan gets struck off, her real plate lands
    const items = ['Boiled chicken', 'Plain salads', 'Protein shakes', 'Diet food'];
    const strike = (i: number) => ease(t, w.a + 0.35 + i * 0.18, 0.25);
    const off = ease(t, w.same - 0.2, 0.4);
    const land = ease(t, w.same, 0.5);
    return (
      <Scene t={t} w={w}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, opacity: 1 - off * 0.85, scale: `${lerp(off, 1, 0.8)}`, translate: `0 ${-off * 120}px`}}>
          <Small t={t} at={w.a} text="No diet plan" size={46} color="rgba(255,255,255,0.7)" />
          {items.map((txt, i) => (
            <div key={i} style={{position: 'relative', fontFamily: MONT, fontWeight: 900, fontSize: 84, color: 'rgba(255,255,255,0.88)', letterSpacing: -2, opacity: ease(t, w.a + 0.1 + i * 0.12, 0.3)}}>
              {txt}
              <div style={{position: 'absolute', left: -10, right: -10, top: '52%', height: 10, borderRadius: 9, background: '#FF4B4B', transformOrigin: 'left', scale: `${strike(i)} 1`, boxShadow: '0 0 14px rgba(255,75,75,0.7)'}} />
            </div>
          ))}
        </div>
        {land > 0 ? (
          <>
            {at(540, 940, <div style={{scale: `${lerp(land, 1.4, 1)}`, opacity: land, filter: 'drop-shadow(0 0 40px rgba(59,224,106,0.6))'}}><RoundPic src={PLATE} size={600} ring={12} /></div>)}
            {at(540, 1340, <Big t={t} at={w.same + 0.15} text="Home-cooked" size={120} />)}
          </>
        ) : null}
      </Scene>
    );
  }
  if (o === 4) {
    // one plate deals out into five, like cards, one for each of the family
    const fan = ease(t, w.same, 0.7);
    return (
      <Scene t={t} w={w}>
        {at(540, 330, <Big t={t} at={w.a + 0.05} text="Home-cooked" size={140} />)}
        {[-2, -1, 1, 2, 0].map((d, i) => (
          <div key={i} style={{position: 'absolute', left: 540 - 190, top: 620, width: 380, height: 520, borderRadius: 28, overflow: 'hidden', border: `5px solid ${W}`,
            boxShadow: d === 0 ? '0 0 60px rgba(59,224,106,0.6), 0 30px 60px -20px rgba(0,0,0,0.8)' : '0 30px 60px -20px rgba(0,0,0,0.8)',
            transformOrigin: '50% 160%', rotate: `${d * 13 * fan}deg`, opacity: d === 0 ? ease(t, w.a + 0.2, 0.4) : fan, scale: `${d === 0 ? lerp(ease(t, w.a + 0.2, 0.5), 1.2, 1) : 0.92}`}}>
            <Img src={staticFile(PLATE)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: d === 0 ? undefined : 'brightness(0.75)'}} />
          </div>
        ))}
        {at(540, 1330, <Small t={t} at={w.same + 0.6} text="One meal. Five plates." size={52} />)}
      </Scene>
    );
  }
  // 5: a plain full-screen B-roll of her plate with a small tag, like the before / after
  const tp = ease(t, w.a + 0.15, 0.4);
  return (
    <Scene t={t} w={w} sky="#000">
      <AbsoluteFill style={{scale: `${lerp(clamp((t - w.a) / 3.2), 1.0, 1.08)}`}}>
        <Img src={staticFile(PLATE)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 64%, rgba(0,0,0,0.8) 84%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 130, display: 'flex', justifyContent: 'center', opacity: tp, translate: `0 ${(1 - tp) * -20}px`}}>
        <div style={{padding: '16px 34px 18px', borderRadius: 999, background: 'rgba(8,12,10,0.62)', border: '2px solid rgba(255,255,255,0.35)', fontFamily: MONT, fontWeight: 900, fontSize: 50, color: G1}}>Home-cooked</div>
      </div>
    </Scene>
  );
};

// ---------- 9. Day 1 -> Day 15 ----------
const D15Opt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const photo = (src: string, w: number, h: number, label?: string) => (
    <div style={{width: w, height: h, borderRadius: 24, overflow: 'hidden', border: `5px solid ${W}`, boxShadow: '0 0 50px rgba(59,224,106,0.3), 0 30px 60px -20px rgba(0,0,0,0.8)', position: 'relative'}}>
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 40%'}} />
      {label ? <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 90, background: 'linear-gradient(rgba(0,0,0,0), rgba(0,0,0,0.75))'}} /> : null}
      {label ? <div style={{position: 'absolute', left: 0, right: 0, bottom: 18, textAlign: 'center', fontFamily: MONT, fontWeight: 900, fontSize: 44, color: W}}>{label}</div> : null}
    </div>
  );
  if (o === 'A') {
    // the day counter rolls from 1 to 15 while the two photos swing in
    const n = Math.max(1, Math.round(lerp(ease(t, D15.a + 0.15, 1.3), 1, 15)));
    return (
      <Scene t={t} w={D15}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 230, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <Small t={t} at={D15.a} text="Day" size={60} />
          <div style={{filter: GLOW}}><div style={{fontFamily: MONT, fontWeight: 900, fontSize: 280, letterSpacing: -10, lineHeight: 0.9, ...GTEXT, fontVariantNumeric: 'tabular-nums'}}>{n}</div></div>
        </div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 660, display: 'flex', justifyContent: 'center', gap: 40}}>
          <In3D t={t} at={D15.a + 0.25} from="left">{photo('varuna/d15_a.jpg', 400, 680)}</In3D>
          <In3D t={t} at={D15.a + 1.2} from="right">{photo('varuna/d15_b.jpg', 400, 680)}</In3D>
        </div>
        {at(540, 1420, <GreenPill t={t} at={D15.kg} text="−2.5 kg" size={70} />)}
      </Scene>
    );
  }
  // B: days 1..15 fly out of the screen at the camera, then the Day 15 photo lands
  const cx = 540, cy = 860;
  const land = ease(t, D15.a + 1.45, 0.5);
  return (
    <Scene t={t} w={D15}>
      {Array.from({length: 15}, (_, i) => {
        const t0 = D15.a + 0.05 + i * 0.085;
        const p = (t - t0) / 0.75;
        if (p <= 0 || p >= 1) return null;
        const a = i * 2.39996;
        const s = 0.2 + p * p * 2.6;
        const r = p * p * 520;
        return at(cx + Math.cos(a) * r, cy + Math.sin(a) * r * 1.3, (
          <div style={{width: 150, height: 150, borderRadius: 30, background: i === 14 ? `linear-gradient(180deg, ${G1}, ${G2})` : 'rgba(255,255,255,0.1)', border: '2px solid rgba(255,255,255,0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontFamily: MONT, fontWeight: 900, fontSize: 80, color: W, scale: `${s}`, opacity: Math.min(1, p * 5) * (1 - clamp((p - 0.75) / 0.25)), boxShadow: '0 0 30px rgba(59,224,106,0.3)'}}>{i + 1}</div>
        ), i);
      })}
      {land > 0 ? (
        <>
          {at(540, 330, <Small t={t} at={D15.a + 1.45} text="Day 1  →  Day 15" size={58} />)}
          {at(cx, cy + 20, <div style={{...blurIn(land, 0), scale: `${lerp(land, 1.4, 1)}`}}>{photo('varuna/day15.jpg', 760, 760)}</div>)}
        </>
      ) : null}
      {at(540, 1340, <GreenPill t={t} at={D15.kg} text="−2.5 kg" size={70} />)}
    </Scene>
  );
};

// ---------- 10. Before / after ----------
const WAIST = [42, 42, 40, 39.5, 36, 35.25, 35];
const BAOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (o === 'A') {
    // one card flips in 3D from before to after, a giant glowing 90 DAYS behind it
    const flip = tween(t, BA.p2 + 0.1, 0.75, EASE_IN_OUT);
    const big = ease(t, BA.days - 0.05, 0.5);
    const kg = t >= BA.kg - 0.02 ? popAt(t, BA.kg) : 0;
    const face = (src: string, back?: boolean): React.ReactNode => (
      <div style={{position: 'absolute', inset: 0, borderRadius: 30, overflow: 'hidden', border: `6px solid ${W}`, backfaceVisibility: 'hidden', transform: back ? 'rotateY(180deg)' : undefined, boxShadow: '0 0 70px rgba(59,224,106,0.35)'}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 75%'}} />
      </div>
    );
    return (
      <Scene t={t} w={BA}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 170, textAlign: 'center', fontFamily: ANTON, fontSize: 300, lineHeight: 1, color: 'transparent', WebkitTextStroke: `4px ${G1}`, letterSpacing: 6,
          opacity: big * 0.9, scale: `${lerp(big, 1.2, 1)}`, filter: `drop-shadow(0 0 24px rgba(59,224,106,0.6))`}}>90 DAYS</div>
        <div style={{position: 'absolute', left: 540 - 270, top: 500, width: 540, height: 940, perspective: 2000}}>
          <div style={{position: 'absolute', inset: 0, transformStyle: 'preserve-3d', transform: `rotateY(${flip * 180}deg) scale(${1 + Math.sin(flip * Math.PI) * 0.06})`, ...blurIn(ease(t, BA.a, 0.4), 0)}}>
            {face('varuna/ba_before.jpg')}
            {face('varuna/ba_after.jpg', true)}
          </div>
        </div>
        {kg > 0 ? (
          <div style={{position: 'absolute', left: 690, top: 1180, width: 290, height: 290, borderRadius: 999, background: `linear-gradient(180deg, ${G1}, ${G2})`, border: `8px solid ${W}`, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center',
            boxShadow: '0 0 60px rgba(59,224,106,0.6)', scale: `${lerp(Math.min(1.08, kg), 0.3, 1)}`, opacity: Math.min(1, kg * 3)}}>
            <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 92, color: W, letterSpacing: -3}}>−7 kg</span>
          </div>
        ) : null}
      </Scene>
    );
  }
  // B: her real waist line drawn as a neon graph, before photo at the top of it, after photo at the bottom
  const draw = ease(t, BA.a + 0.3, Math.max(1, BA.kg - BA.a - 0.2));
  const x0 = 170, x1 = 910, y0 = 760, y1 = 1180;
  const pts = WAIST.map((v, i) => [lerp(i / (WAIST.length - 1), x0, x1), lerp((42 - v) / 7, y0, y1)] as Pt);
  const path = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ');
  const v = lerp(ease(t, BA.days, Math.max(0.6, BA.kg + 0.3 - BA.days)), 0, 7);
  return (
    <Scene t={t} w={BA}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 200, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{filter: GLOW, opacity: ease(t, BA.days - 0.1, 0.3)}}><div style={{fontFamily: MONT, fontWeight: 900, fontSize: 230, letterSpacing: -9, lineHeight: 0.95, ...GTEXT, fontVariantNumeric: 'tabular-nums'}}>−{v.toFixed(1)} kg</div></div>
        <Small t={t} at={BA.days} text="in 90 days" size={52} />
      </div>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        {[0, 1, 2, 3].map((i) => <line key={i} x1={x0 - 40} x2={x1 + 40} y1={lerp(i / 3, y0, y1)} y2={lerp(i / 3, y0, y1)} stroke="rgba(255,255,255,0.07)" strokeWidth={2} />)}
        <defs><linearGradient id="vbaf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="rgba(59,224,106,0.28)" /><stop offset="1" stopColor="rgba(59,224,106,0)" /></linearGradient></defs>
        <path d={`${path} L ${x1} ${y1 + 140} L ${x0} ${y1 + 140} Z`} fill="url(#vbaf)" style={{clipPath: `inset(0 ${(1 - draw) * 100}% 0 0)`}} />
        <path d={path} fill="none" stroke={G1} strokeWidth={22} strokeOpacity={0.25} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} style={{filter: 'blur(8px)'}} />
        <path d={path} fill="none" stroke={G1} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        {pts.map((p, i) => (draw * (WAIST.length - 1) >= i - 0.01 ? <circle key={i} cx={p[0]} cy={p[1]} r={11} fill="#030806" stroke={G1} strokeWidth={6} /> : null))}
      </svg>
      {at(x0 + 20, y0 - 170, <In3D t={t} at={BA.a + 0.1} from="left"><RoundPic src="varuna/ba_before.jpg" size={260} pos="50% 18%" /></In3D>)}
      {at(x0 + 300, y0 - 170, <Small t={t} at={BA.a + 0.4} text="Waist 42 in" size={40} color="rgba(255,255,255,0.85)" />)}
      {at(x1 - 20, y1 + 150, <In3D t={t} at={BA.kg - 0.1} from="right"><RoundPic src="varuna/ba_after.jpg" size={260} pos="50% 18%" /></In3D>)}
      {at(x1 - 300, y1 + 150, <Small t={t} at={BA.kg + 0.2} text="Waist 35 in" size={40} color={G1} />)}
    </Scene>
  );
};

// ---------- 10. Before / after: full-screen B-roll, the before photo, then the after photo ----------
export const BA_SWITCH = 29.95;
const BARoll: React.FC<{t: number}> = ({t}) => {
  if (t < BA.a - 0.02 || t > BA.b + 0.32) return null;
  const o = Math.min(tween(t, BA.a, 0.18, EASE_OUT), 1 - tween(t, BA.b, 0.3, EASE_IN));
  const after = t >= BA_SWITCH;
  const t0 = after ? BA_SWITCH : BA.a;
  const zoomIn = lerp(clamp((t - t0) / 2.2), after ? 1.1 : 1.0, after ? 1.0 : 1.07);
  const flash = after ? 1 - tween(t, BA_SWITCH, 0.22, EASE_OUT) : 0;
  const tag = (txt: string, sub: string, at0: number) => {
    const p = tween(t, at0 + 0.1, 0.4, EASE_OUT);
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 130, display: 'flex', justifyContent: 'center', opacity: p, translate: `0 ${(1 - p) * -20}px`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, padding: '16px 34px 18px', borderRadius: 999, background: 'rgba(8,12,10,0.62)', border: '2px solid rgba(255,255,255,0.35)', backdropFilter: 'blur(10px)'}}>
          <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 50, color: after ? G1 : W, letterSpacing: -1}}>{txt}</span>
          <span style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 40, color: 'rgba(255,255,255,0.85)'}}>{sub}</span>
        </div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{opacity: o, background: '#000'}}>
      <Img src={staticFile(after ? 'varuna/ba_after_fs.jpg' : 'varuna/ba_before_fs.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 30%', scale: `${zoomIn}`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 64%, rgba(0,0,0,0.8) 82%, rgba(0,0,0,0.86) 100%)'}} />
      {after ? tag('After', 'Jan 14', BA_SWITCH) : tag('Before', 'Nov 1', BA.a)}
      {flash > 0 ? <AbsoluteFill style={{background: W, opacity: flash * 0.85}} /> : null}
    </AbsoluteFill>
  );
};

export type VarunaOpts = {layer?: 'all' | 'behind' | 'front' | 'top'; opt?: Opt; food?: FoodPick};
export const VarunaReel: React.FC<VarunaOpts> = ({layer = 'all', food = 2}) => {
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
      <DayOpt t={t} o="A" />
      <TodoOpt t={t} o="B" />
      <BhavikaTag t={t} />
      {food ? <FoodNew t={t} o={food} /> : <FoodOpt t={t} o="A" />}
      <GymClip t={t} />
      <D15Opt t={t} o="A" />
      <BARoll t={t} />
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
