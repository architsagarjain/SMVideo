import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {EASE_IN, EASE_IN_OUT, EASE_OUT, lerp, tween} from '../theme';
import {ANTON, popAt} from '../series/kit2';
import {BRAND, GROT} from '../ads/extras';
import plan from './plan.json';

/**
 * Case study 3 (Ruchika), built from the Varuna reel (case study 2), in the style of the Priya v2 reel: word-by-word "lp" subtitles on her chest with one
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
export const RUCHIKA_FRAMES = P.ev.FRAMES;
const E = P.ev;
// screen windows (output seconds); no two screens ever overlap
export const HOOK = {a: 0, b: E.hook.b, before: E.hook.before, after: E.hook.after};
export const RUCH = {a: E.ruch.a, b: E.ruch.b};
export const LIFE = {a: E.life.a, b: E.life.b};
const LIFE_P = (P.ev.life as unknown as {p: number[]}).p;
export const BHAV = {a: E.bhav.a, b: E.bhav.b};
export const WORK = {a: E.work.a, b: E.work.b, job: E.work.job, meet: E.work.meet};
export const HOME = {a: E.home.a, b: E.home.b, db: E.home.db, band: E.home.band, room: E.home.room};
export const BA = {a: E.ba.a, b: E.ba.b, s1: E.ba.s1, s2: E.ba.s2, s3: E.ba.s3};
export const U60 = {a: E.u60.a, b: E.u60.b, u: E.u60.u};
export const LIFE2 = {a: E.life2.a, b: E.life2.b, job: E.life2.job, trav: E.life2.trav, eat: E.life2.eat, food: E.life2.food, drinks: E.life2.drinks};
export const TEST = {a: 999, b: 999};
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
const HIDE: number[] = [];
const LpSubs: React.FC<{t: number; where: 'behind' | 'top'; hide?: number[]}> = ({t, where, hide = []}) => {
  if (t >= COACH.at - 0.1 || inWin(t, TEST, 0.0)) return null;
  const n = chunkAt(t);
  if (n < SUB_FROM) return null;
  const c = P.chunks[n];
  const next = P.chunks[n + 1]?.times[0] ?? c.e + 0.5;
  const out = 1 - tween(t, next - 0.13, 0.1, EASE_IN);
  // a line said just before the testimonial is gone by the time the call fills the screen
  const outT = c.e <= TEST.a + 0.01 ? 1 - tween(t, TEST.a - 0.14, 0.1, EASE_IN) : 1;
  // a line keeps the look of the screen it started on, and leaves together with that screen
  const home = [...SCENES, LIFE, BA].find((w) => c.times[0] >= w.a - 0.15 && c.times[0] < w.b);
  const outS = home ? 1 - tween(t, home.b, 0.22, EASE_IN) : 1;
  if (out * outT * outS <= 0 || HIDE.includes(n) || hide.includes(n)) return null;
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
      <div style={{position: 'absolute', left: 70, right: 70, top: home === LIFE ? 1600 : 1530, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 14, opacity: out * outT * outS}}>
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
// Hook page: "How did we help Ruchika, a super busy HR professional" with her before / after popping in
// ------------------------------------------------------------------------------------------------
const HOOK_WORDS = P.chunks.slice(0, 2).flatMap((c) => c.toks.map((tk, i) => ({tk, at: c.times[i], k: c.keys[i]})));
const HOOK_LINES = [[0, 1, 2], [3, 4], [5, 6, 7], [8], [9]];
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
  return (
    <AbsoluteFill style={{translate: `0 ${-out * 660}px`, filter: out > 0.02 ? `blur(${out * 7}px)` : undefined}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 590, background: '#0D0D0F', boxShadow: out > 0 ? '0 24px 40px -10px rgba(0,0,0,0.45)' : undefined}} />
      {photo('ruchika/before_front.jpg', HOOK.before, 44, 'Before', '50% 40%')}
      {photo('ruchika/after_front.jpg', HOOK.after, 274, 'After', '50% 40%')}
      <div style={{position: 'absolute', left: 540, top: 70, fontFamily: TIGHT, fontSize: 88, lineHeight: 0.95, letterSpacing: -2.6}}>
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
const RuchikaSticker: React.FC<{t: number}> = ({t}) => {
  if (t < RUCH.a || t > RUCH.b + 0.3) return null;
  const k = popAt(t, RUCH.a);
  const o = 1 - tween(t, RUCH.b, 0.3, EASE_IN);
  const d = tween(t, RUCH.a + 0.35, 0.5, EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', right: 90, top: 50, height: 600, scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3), transformOrigin: '50% 100%'}}>
        <Img src={staticFile('ruchika/ruchika_cut.png')} style={{height: 600, filter: OUTLINE}} />
      </div>
      <div style={{position: 'absolute', left: 70, top: 170, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 8}}>
        <NameBlock t={t} at={RUCH.a + 0.2} text="Ruchika" />
        <RoleBlock t={t} at={RUCH.a + 0.45} text="HR professional" />
      </div>
      <Connector from={[400, 198]} c1={[500, 90]} c2={[640, 90]} to={[740, 170]} d={d} color={COACH_GREEN} />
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
const Emoji: React.FC<{name: string; size: number}> = ({name, size}) => <Img src={staticFile(`ruchika/emoji/${name}.png`)} style={{width: size, height: size}} />;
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
          <Img src={staticFile('brand/peakx_key.png')} style={{width: 760, scale: `${lerp(Math.min(1.04, k), 0.85, 1)}`}} />
          <div style={{padding: '22px 48px', borderRadius: 999, background: GREEN, fontFamily: TIGHT, fontWeight: 800, fontSize: 46, color: '#06130A', letterSpacing: -0.5}}>Comment “COACH”</div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

const HerPreview: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{scale: `${zoom(t)}`, transformOrigin: `${ZOOM_ORIGIN.x}px ${ZOOM_ORIGIN.y}px`}}>
    <Sequence durationInFrames={Math.round(S0 * FPS)} layout="none">
      <OffthreadVideo src={staticFile('ruchika/footage_1080.mp4')} muted style={{width: 1080, height: 1920}} />
    </Sequence>
    <Sequence from={Math.round((S0 + G) * FPS)} layout="none">
      <OffthreadVideo src={staticFile('ruchika/footage_1080.mp4')} startFrom={Math.round(S0 * FPS)} muted style={{width: 1080, height: 1920}} />
    </Sequence>
  </AbsoluteFill>
);

// ------------------------------------------------------------------------------------------------
// Full-screen scenes, in the landing video's look: dark moving grid, green glow,
// depth and motion. Two designs each, picked with the `opt` prop (A / B).
// ------------------------------------------------------------------------------------------------
export type Opt = 'A' | 'B' | 'C' | 'D';
const G1 = '#3BE06A';
const G2 = '#13B13E';
const GLOW = 'drop-shadow(0 0 22px rgba(46,214,96,0.35)) drop-shadow(0 6px 16px rgba(0,0,0,0.55))';
const GTEXT: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #B8FFCB 0%, #4BE77A 42%, #13B13E 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const SCENES = [WORK, HOME, U60, LIFE2];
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

// ---------- Full-screen photo B-roll (her life: travelling, eating out, a drink) ----------
const LIFE_SHOTS = [
  {src: 'ruchika/life_beach.jpg', at: LIFE.a, pos: '50% 45%', tag: 'Travelling'},
  {src: 'ruchika/life_surf.jpg', at: LIFE_P[1] + 0.32, pos: '45% 50%', tag: 'Travelling'},
  {src: 'ruchika/life_night.jpg', at: LIFE_P[2] - 0.05, pos: '50% 40%', tag: 'Eating out'},
  {src: 'ruchika/life_drink.jpg', at: LIFE_P[3] - 0.05, pos: '50% 35%', tag: 'A drink'},
];
const PhotoRoll: React.FC<{t: number}> = ({t}) => {
  if (t < LIFE.a - 0.02 || t > LIFE.b + 0.32) return null;
  const o = Math.min(tween(t, LIFE.a, 0.15, EASE_OUT), 1 - tween(t, LIFE.b, 0.3, EASE_IN));
  let i = 0;
  LIFE_SHOTS.forEach((s, j) => { if (t >= s.at) i = j; });
  const s = LIFE_SHOTS[i];
  const k = clamp((t - s.at) / 3);
  const flash = i ? 1 - tween(t, s.at, 0.2, EASE_OUT) : 0;
  return (
    <AbsoluteFill style={{opacity: o, background: '#000'}}>
      <Img src={staticFile(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: s.pos, scale: `${lerp(k, 1.08, 1.0)}`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 66%, rgba(0,0,0,0.75) 84%, rgba(0,0,0,0.85) 100%)'}} />
      {flash > 0 ? <AbsoluteFill style={{background: W, opacity: flash * 0.8}} /> : null}
    </AbsoluteFill>
  );
};

// ---------- "A 9–9 job, back to back meetings" ----------
const HOURS = ['9 AM', '10 AM', '11 AM', '12 PM', '1 PM', '2 PM', '3 PM', '4 PM', '5 PM', '6 PM', '7 PM', '8 PM', '9 PM'];
const WorkOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (o === 'A') {
    // her calendar fills hour by hour until there's no gap left between 9 and 9
    const top = 330, rowH = 82, x0 = 270, w = 640;
    const stepT = (WORK.meet + 0.55 - WORK.job) / 12;
    return (
      <Scene t={t} w={WORK}>
        {at(540, 250, <div style={{display: 'flex', alignItems: 'center', gap: 18}}><In3D t={t} at={WORK.a + 0.05}><Emoji name="calendar" size={92} /></In3D><Small t={t} at={WORK.a + 0.1} text="Her workday" size={52} color="rgba(255,255,255,0.8)" /></div>)}
        {HOURS.map((h, j) => (
          <div key={h} style={{position: 'absolute', left: 90, top: top + j * rowH - 18, width: 150, textAlign: 'right', fontFamily: TIGHT, fontWeight: 700, fontSize: 30, color: 'rgba(255,255,255,0.55)', opacity: ease(t, WORK.a + 0.05 + j * 0.02, 0.3)}}>{h}</div>
        ))}
        {HOURS.map((h, j) => <div key={h} style={{position: 'absolute', left: x0, top: top + j * rowH, width: w, height: 2, background: 'rgba(255,255,255,0.12)', opacity: ease(t, WORK.a, 0.3)}} />)}
        {Array.from({length: 12}, (_, j) => {
          const a0 = WORK.job + j * stepT;
          if (t < a0 - 0.02) return null;
          const k = popAt(t, a0);
          return (
            <div key={j} style={{position: 'absolute', left: x0 + 8, top: top + j * rowH + 5, width: w - 16, height: rowH - 10, borderRadius: 14,
              background: `linear-gradient(90deg, ${j % 2 ? '#1FA64A' : '#2FCF62'}, ${j % 2 ? '#13873A' : '#1BAA4C'})`, boxShadow: '0 0 26px rgba(59,224,106,0.35)',
              scale: `${lerp(Math.min(1.04, k), 0.7, 1)}`, opacity: Math.min(1, k * 3), transformOrigin: '0% 50%', display: 'flex', alignItems: 'center', paddingLeft: 26, gap: 14}}>
              <div style={{width: 10, height: 34, borderRadius: 6, background: 'rgba(255,255,255,0.9)'}} />
              <div style={{width: 180 + ((j * 97) % 170), height: 16, borderRadius: 9, background: 'rgba(255,255,255,0.55)'}} />
            </div>
          );
        })}
      </Scene>
    );
  }
  // B: a clock whose hand sweeps from 9 round to 9 while the green arc closes the whole face
  const cx = 540, cy = 860, R = 330, SW = 70, C = 2 * Math.PI * R;
  const p = ease(t, WORK.job - 0.1, WORK.meet + 0.6 - WORK.job);
  const ang = (9 / 12) * 360 + p * 360;
  const pt = (h: number, r: number) => {
    const a = (h / 12) * Math.PI * 2 - Math.PI / 2;
    return [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  };
  return (
    <Scene t={t} w={WORK}>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: ease(t, WORK.a, 0.35)}}>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={SW} />
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={G1} strokeWidth={SW} strokeDasharray={`${C * p} ${C}`} transform={`rotate(180 ${cx} ${cy})`} style={{filter: `drop-shadow(0 0 20px ${G1})`}} />
        {Array.from({length: 12}, (_, h) => {
          const [x1, y1] = pt(h, R + SW / 2 + 12), [x2, y2] = pt(h, R + SW / 2 + (h % 3 ? 26 : 42));
          return <line key={h} x1={x1} y1={y1} x2={x2} y2={y2} stroke="rgba(255,255,255,0.4)" strokeWidth={h % 3 ? 3 : 6} strokeLinecap="round" />;
        })}
        <line x1={cx} y1={cy} x2={cx + Math.cos(((ang - 90) * Math.PI) / 180) * (R - 70)} y2={cy + Math.sin(((ang - 90) * Math.PI) / 180) * (R - 70)} stroke={W} strokeWidth={14} strokeLinecap="round" />
        <circle cx={cx} cy={cy} r={20} fill={W} />
      </svg>
      {[[0, '12'], [3, '3'], [6, '6'], [9, '9']].map(([h, l]) => {
        const [x, y] = pt(h as number, R + 92);
        return at(x, y, <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 44, color: h === 9 ? G1 : 'rgba(255,255,255,0.55)', opacity: ease(t, WORK.a + 0.15, 0.4)}}>{l}</span>, String(l));
      })}
      {at(540, 330, <Small t={t} at={WORK.a + 0.1} text="9 AM → 9 PM" size={56} color="rgba(255,255,255,0.85)" />)}
    </Scene>
  );
};

// ---------- "She didn't even own a dumbbell. We started with resistance band in her own room." ----------
const Dumbbell: React.FC<{size: number}> = ({size}) => (
  <svg width={size} height={size * 0.5} viewBox="0 0 200 100">
    <defs><linearGradient id="dbm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#E9EEF0" /><stop offset="0.5" stopColor="#9AA3A8" /><stop offset="1" stopColor="#4C5459" /></linearGradient></defs>
    <rect x="52" y="42" width="96" height="16" rx="6" fill="url(#dbm)" />
    {[14, 34, 146, 166].map((x, i) => <rect key={i} x={x} y={i % 3 ? 14 : 22} width={20} height={i % 3 ? 72 : 56} rx={7} fill="url(#dbm)" />)}
  </svg>
);
const Band: React.FC<{size: number; stretch: number}> = ({size, stretch}) => {
  const sag = 150 - stretch * 120;
  return (
    <svg width={size} height={size * 0.6} viewBox="0 0 400 240" style={{overflow: 'visible'}}>
      <path d={`M70 60 Q 200 ${60 + sag * 2}, 330 60`} fill="none" stroke={G1} strokeWidth={22} strokeLinecap="round" style={{filter: `drop-shadow(0 0 16px ${G1})`}} />
      <path d={`M70 60 Q 200 ${60 + sag * 2}, 330 60`} fill="none" stroke="rgba(255,255,255,0.4)" strokeWidth={5} strokeLinecap="round" />
      {[20, 320].map((x) => <rect key={x} x={x} y={30} width={60} height={60} rx={18} fill="#1B1F1D" stroke="rgba(255,255,255,0.85)" strokeWidth={6} />)}
    </svg>
  );
};
const HomeOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const x = tween(t, HOME.db + 0.25, 0.3, EASE_OUT);
  const gone = ease(t, HOME.band - 0.25, 0.35);
  const stretch = 0.5 + 0.5 * Math.sin((t - HOME.band) * 5.5);
  if (o === 'A') {
    // the dumbbell gets crossed out and drops away, a glowing band stretches in, a house draws round it
    const house = ease(t, HOME.room - 0.35, 0.6);
    const hp = 'M140 520 L540 190 L940 520 L940 1160 L140 1160 Z';
    return (
      <Scene t={t} w={HOME}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 640, display: 'flex', justifyContent: 'center', opacity: 1 - gone, translate: `0 ${gone * 260}px`, scale: `${lerp(gone, 1, 0.7)}`}}>
          <In3D t={t} at={HOME.a + 0.1}>
            <div style={{position: 'relative'}}>
              <Dumbbell size={760} />
              <svg width={760} height={380} viewBox="0 0 560 280" style={{position: 'absolute', left: 0, top: 0}}>
                <path d="M60 20 L500 260" stroke="#FF4747" strokeWidth={30} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - x} />
                <path d="M500 20 L60 260" stroke="#FF4747" strokeWidth={30} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp(x * 2 - 1)} />
              </svg>
            </div>
          </In3D>
        </div>
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          <path d={hp} fill="none" stroke="rgba(255,255,255,0.85)" strokeWidth={14} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - house} />
        </svg>
        {gone > 0 ? (
          <div style={{position: 'absolute', left: 0, right: 0, top: 660, display: 'flex', justifyContent: 'center'}}>
            <In3D t={t} at={HOME.band - 0.1} from="right"><Band size={720} stretch={stretch} /></In3D>
          </div>
        ) : null}
      </Scene>
    );
  }
  // B: giant GYM gets struck out, HOME rises in green under it with the house and the band
  return (
    <Scene t={t} w={HOME}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 420, display: 'flex', justifyContent: 'center'}}>
        <div style={{position: 'relative', opacity: lerp(gone, 1, 0.4)}}>
          <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 250, lineHeight: 1, color: 'transparent', WebkitTextStroke: '6px rgba(255,255,255,0.75)', letterSpacing: -6, opacity: ease(t, HOME.a, 0.3)}}>GYM</div>
          <div style={{position: 'absolute', left: -20, top: '48%', height: 26, borderRadius: 14, background: '#FF4747', width: `calc(${x * 100}% + 40px)`, boxShadow: '0 4px 16px rgba(0,0,0,0.5)'}} />
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 760, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 30}}>
        <In3D t={t} at={HOME.band - 0.1}><Emoji name="house" size={220} /></In3D>
        <Big t={t} at={HOME.band} text="HOME" size={230} />
      </div>
      {gone > 0 ? <div style={{position: 'absolute', left: 0, right: 0, top: 1080, display: 'flex', justifyContent: 'center'}}><In3D t={t} at={HOME.band + 0.15} from="right"><Band size={560} stretch={stretch} /></In3D></div> : null}
    </Scene>
  );
};

// ---------- Full-screen before / after: front, then side for the waist ----------
const BA_SHOTS = [
  {src: 'ruchika/before_front.jpg', at: BA.a, tag: 'Before', sub: 'Day 1'},
  {src: 'ruchika/after_front.jpg', at: BA.s1, tag: 'After', sub: 'Day 90'},
  {src: 'ruchika/before_side.jpg', at: BA.s2, tag: 'Before', sub: 'Day 1'},
  {src: 'ruchika/after_side.jpg', at: BA.s3, tag: 'After', sub: 'Day 90'},
];
const BARoll: React.FC<{t: number}> = ({t}) => {
  if (t < BA.a - 0.02 || t > BA.b + 0.32) return null;
  const o = Math.min(tween(t, BA.a, 0.18, EASE_OUT), 1 - tween(t, BA.b, 0.3, EASE_IN));
  let i = 0;
  BA_SHOTS.forEach((s, j) => { if (t >= s.at) i = j; });
  const s = BA_SHOTS[i];
  const after = s.tag === 'After';
  const zoomIn = lerp(clamp((t - s.at) / 2.2), after ? 1.1 : 1.0, after ? 1.0 : 1.07);
  const flash = i ? 1 - tween(t, s.at, 0.22, EASE_OUT) : 0;
  const p = tween(t, s.at + 0.1, 0.4, EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: o, background: '#000'}}>
      <Img src={staticFile(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 40%', scale: `${zoomIn}`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 64%, rgba(0,0,0,0.8) 82%, rgba(0,0,0,0.86) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 130, display: 'flex', justifyContent: 'center', opacity: p, translate: `0 ${(1 - p) * -20}px`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, padding: '16px 34px 18px', borderRadius: 999, background: 'rgba(8,12,10,0.62)', border: '2px solid rgba(255,255,255,0.35)', backdropFilter: 'blur(10px)'}}>
          <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 50, color: after ? G1 : W, letterSpacing: -1}}>{s.tag}</span>
          <span style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 40, color: 'rgba(255,255,255,0.85)'}}>{s.sub}</span>
        </div>
      </div>
      {flash > 0 ? <AbsoluteFill style={{background: W, opacity: flash * 0.85}} /> : null}
    </AbsoluteFill>
  );
};

// ---------- "the girl who wasn't sure she could do it went under 60 for the first time in years" ----------
const QUOTE = ['Starting from 67 kg and after 3 months I finally', 'went under 60 kg', 'is something surreal for me at this stage'];
const U60Opt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (o === 'A') {
    // her own message to Bhavika, rebuilt clean and big; the line that matches lights up green
    const k = popAt(t, U60.a + 0.1);
    const hi = ease(t, U60.u - 0.1, 0.35);
    return (
      <Scene t={t} w={U60}>
        {at(540, 450, <Small t={t} at={U60.a + 0.05} text="Her message to Bhavika" size={48} color="rgba(255,255,255,0.75)" />)}
        <div style={{position: 'absolute', left: 90, right: 90, top: 560, scale: `${lerp(Math.min(1.04, k), 0.85, 1)}`, opacity: Math.min(1, k * 3)}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22, marginBottom: 22}}>
            <div style={{width: 96, height: 96, borderRadius: 999, overflow: 'hidden', border: `4px solid ${G1}`}}>
              <Img src={staticFile('ruchika/life_night.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '52% 22%', scale: '2.4', translate: '0 30%'}} />
            </div>
            <div style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 46, color: W}}>Ruchika</div>
          </div>
          <div style={{background: '#1F2C24', borderRadius: '8px 40px 40px 40px', padding: '44px 50px 30px', boxShadow: '0 30px 60px -20px rgba(0,0,0,0.8), 0 0 50px rgba(59,224,106,0.12)', border: '2px solid rgba(255,255,255,0.08)'}}>
            <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 56, lineHeight: 1.28, color: 'rgba(255,255,255,0.92)', letterSpacing: -0.5}}>
              {QUOTE[0]}{' '}
              <span style={{position: 'relative', whiteSpace: 'nowrap', color: hi > 0.5 ? '#06130A' : W, fontWeight: 800}}>
                <span style={{position: 'absolute', left: -8, right: -8, top: 4, bottom: 0, borderRadius: 10, background: G1, transformOrigin: '0% 50%', scale: `${hi} 1`, boxShadow: hi > 0.5 ? '0 0 30px rgba(59,224,106,0.6)' : undefined}} />
                <span style={{position: 'relative'}}>{QUOTE[1]}</span>
              </span>{' '}
              {QUOTE[2]}
            </div>
            <div style={{textAlign: 'right', marginTop: 16, fontFamily: TIGHT, fontWeight: 500, fontSize: 30, color: 'rgba(255,255,255,0.45)'}}>8:59 PM</div>
          </div>
        </div>
      </Scene>
    );
  }
  // B: a digital scale readout ticks down from 67.0 and lands under 60
  const p = ease(t, U60.a + 0.3, U60.u - U60.a - 0.3);
  const v = lerp(p, 67.0, 59.7);
  const done = t >= U60.u;
  const glow = done ? popAt(t, U60.u) : 0;
  return (
    <Scene t={t} w={U60}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 470, display: 'flex', justifyContent: 'center'}}>
        <In3D t={t} at={U60.a + 0.05}>
          <div style={{width: 860, height: 760, borderRadius: 120, background: 'linear-gradient(180deg, #2A2F2C, #121513)', boxShadow: '0 40px 80px -30px rgba(0,0,0,0.9), inset 0 4px 0 rgba(255,255,255,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{width: 640, height: 320, borderRadius: 36, background: '#030806', border: '4px solid rgba(255,255,255,0.1)', display: 'flex', alignItems: 'baseline', justifyContent: 'center', gap: 20, paddingTop: 60, boxSizing: 'border-box',
              boxShadow: done ? `0 0 ${60 * Math.min(1, glow)}px rgba(59,224,106,0.6)` : 'inset 0 0 30px rgba(0,0,0,0.8)'}}>
              <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 190, lineHeight: 1, letterSpacing: -4, fontVariantNumeric: 'tabular-nums', ...(done ? GTEXT : {color: W}), scale: `${done ? lerp(Math.min(1.08, glow), 1.15, 1) : 1}`, display: 'inline-block'}}>{v.toFixed(1)}</span>
              <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 64, color: 'rgba(255,255,255,0.6)'}}>kg</span>
            </div>
          </div>
        </In3D>
      </div>
    </Scene>
  );
};

// ---------- "all of this while working a full-time HR job, traveling, eating out, favourite foods and drinks" ----------
const LIFE_PICS = ['ruchika/life_night.jpg', 'ruchika/life_surf.jpg', 'ruchika/life_concert.jpg', 'ruchika/life_beach.jpg', 'ruchika/life_drink.jpg'];
const Life2Opt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const beats = [LIFE2.a + 0.2, LIFE2.trav, LIFE2.eat, LIFE2.food - 0.2, LIFE2.drinks - 0.1];
  if (o === 'A') {
    // her photos fly at the camera out of the dark, one per beat, the last one stays
    return (
      <Scene t={t} w={LIFE2}>
        <div style={{position: 'absolute', inset: 0, perspective: 1200}}>
          {LIFE_PICS.map((src, j) => {
            const a0 = beats[j];
            if (t < a0 - 0.02) return null;
            const last = j === LIFE_PICS.length - 1;
            const nxt = last ? 99 : beats[j + 1];
            const z = ease(t, a0, 0.6);
            const fly = last ? 0 : ease(t, nxt - 0.05, 0.5);
            const xs = [-180, 190, -150, 170, 0][j];
            return (
              <div key={j} style={{position: 'absolute', left: 540 - 300 + xs * (1 - z * 0.6), top: 330, width: 600, height: 750, borderRadius: 30, overflow: 'hidden', border: `8px solid ${W}`, boxShadow: '0 40px 80px -20px rgba(0,0,0,0.9)',
                transform: `translateZ(${lerp(z, -1400, 0) + fly * 900}px)`, opacity: Math.min(1, z * 2) * (1 - fly)}}>
                <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 40%'}} />
              </div>
            );
          })}
        </div>
      </Scene>
    );
  }
  // B: the photos drop into a neat grid, one per beat, until her whole life is on screen
  const cells = [[90, 280], [560, 280], [90, 740], [560, 740], [325, 1200]].map(([x, y]) => ({x, y}));
  return (
    <Scene t={t} w={LIFE2}>
      {LIFE_PICS.map((src, j) => {
        if (t < beats[j] - 0.02) return null;
        const k = popAt(t, beats[j]);
        const c = cells[j];
        return (
          <div key={j} style={{position: 'absolute', left: c.x, top: c.y, width: 430, height: j === 4 ? 300 : 430, borderRadius: 26, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 30px 60px -20px rgba(0,0,0,0.9)',
            scale: `${lerp(Math.min(1.04, k), 0.6, 1)}`, opacity: Math.min(1, k * 3), translate: `0 ${lerp(Math.min(1, k), -80, 0)}px`}}>
            <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 40%'}} />
          </div>
        );
      })}
    </Scene>
  );
};

export type RuchikaOpts = {layer?: 'all' | 'behind' | 'front' | 'top'; work?: Opt; home?: Opt; u60?: Opt; life?: Opt};
export const RuchikaReel: React.FC<RuchikaOpts> = ({layer = 'all', work = 'A', home = 'A', u60 = 'A', life = 'A'}) => {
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
      <RuchikaSticker t={t} />
      <PhotoRoll t={t} />
      <BhavikaTag t={t} />
      <WorkOpt t={t} o={work} />
      <HomeOpt t={t} o={home} />
      <BARoll t={t} />
      <U60Opt t={t} o={u60} />
      <Life2Opt t={t} o={life} />
    </>
  );
  const top = (
    <>
      <LpSubs t={t} where="top" hide={u60 === 'A' ? [29] : []} />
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
