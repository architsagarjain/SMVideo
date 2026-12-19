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
const MEETS = ['9:00 AM', '10:30 AM', '11:45 AM', '1:00 PM', '2:30 PM', '4:00 PM', '5:30 PM', '7:00 PM', '8:15 PM'];
const WORK_STEP = (WORK.b - 0.25 - (WORK.job + 0.25)) / MEETS.length;
const meetAt = (j: number) => WORK.job + 0.25 + j * WORK_STEP;
const hourLabel = (h: number) => `${((Math.floor(h) + 11) % 12) + 1}${h < 12 ? ' AM' : ' PM'}`;
const WorkOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (o === 'A') {
    // meeting alerts pile in one after another under a giant 9–9
    const n = MEETS.filter((_, j) => t >= meetAt(j) - 0.02).length;
    return (
      <Scene t={t} w={WORK}>
        {at(540, 330, <Big t={t} at={WORK.job} text="9–9" size={300} />)}
        {MEETS.map((m, j) => {
          if (j >= n || n - 1 - j > 5) return null;
          const k = popAt(t, meetAt(j));
          const depth = n - 1 - j;
          const slide = ease(t, meetAt(j + 1) - 0.02, 0.16);
          const y = 560 + (depth - 1 + slide) * 128 + (j === n - 1 ? (1 - Math.min(1, k)) * -140 : 0);
          return (
            <div key={j} style={{position: 'absolute', left: 90, width: 900, top: j === n - 1 ? 560 + (1 - Math.min(1, k)) * -140 : y, opacity: Math.min(1, k * 3) * (1 - depth * 0.12) * (depth === 5 ? 1 - slide : 1), scale: `${1 - depth * 0.025}`,
              display: 'flex', alignItems: 'center', gap: 26, padding: '24px 30px', boxSizing: 'border-box', borderRadius: 34, background: 'rgba(34,40,37,0.94)', border: '2px solid rgba(255,255,255,0.1)',
              boxShadow: j === n - 1 ? '0 0 40px rgba(59,224,106,0.25), 0 20px 40px -16px rgba(0,0,0,0.9)' : '0 16px 30px -16px rgba(0,0,0,0.9)'}}>
              <Emoji name="calendar" size={74} />
              <div style={{flex: 1}}>
                <div style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: W}}>Meeting</div>
                <div style={{fontFamily: TIGHT, fontWeight: 500, fontSize: 32, color: 'rgba(255,255,255,0.6)'}}>{m}</div>
              </div>
              <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 28, color: G1}}>now</div>
            </div>
          );
        })}
      </Scene>
    );
  }
  if (o === 'B') {
    // a giant 9–9, and a clock that races from 9 AM to 9 PM under it
    const p = ease(t, WORK.job + 0.2, WORK.b - WORK.job - 0.45);
    const h = 9 + 12 * p;
    const mm = String(Math.floor((h % 1) * 60)).padStart(2, '0');
    const hh = ((Math.floor(h) + 11) % 12) + 1;
    return (
      <Scene t={t} w={WORK}>
        {at(540, 640, <Big t={t} at={WORK.job} text="9–9" size={420} />)}
        <div style={{position: 'absolute', left: 0, right: 0, top: 930, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 16, opacity: ease(t, WORK.job + 0.1, 0.3)}}>
          <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 150, color: W, letterSpacing: -3, fontVariantNumeric: 'tabular-nums'}}>{hh}:{mm}</span>
          <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 60, color: 'rgba(255,255,255,0.6)'}}>{h < 12 ? 'AM' : 'PM'}</span>
        </div>
        <div style={{position: 'absolute', left: 190, width: 700, top: 1150, height: 14, borderRadius: 7, background: 'rgba(255,255,255,0.12)', opacity: ease(t, WORK.job + 0.1, 0.3)}}>
          <div style={{width: `${p * 100}%`, height: '100%', borderRadius: 7, background: `linear-gradient(90deg, ${G2}, ${G1})`, boxShadow: `0 0 20px ${G1}`}} />
        </div>
      </Scene>
    );
  }
  if (o === 'C') {
    // a video call that keeps filling up: 1, 2, 4, 6, then 9 people
    const counts = [1, 2, 4, 6, 9];
    const stepAt = (i: number) => WORK.job + 0.1 + i * ((WORK.b - WORK.job - 0.5) / 4);
    const n = counts[Math.max(0, counts.filter((_, i) => t >= stepAt(i)).length - 1)];
    const cols = n === 1 ? 1 : n <= 4 ? 2 : 3;
    const rows = Math.ceil(n / cols);
    const gap = 18, box = 940, tw = (box - gap * (cols - 1)) / cols, th = Math.min(tw * 1.15, (1000 - gap * (rows - 1)) / rows);
    const y0 = 360 + (1000 - (rows * th + (rows - 1) * gap)) / 2;
    return (
      <Scene t={t} w={WORK}>
        {at(540, 270, <div style={{display: 'flex', alignItems: 'center', gap: 14, padding: '12px 28px', borderRadius: 999, background: 'rgba(255,255,255,0.08)', border: '2px solid rgba(255,255,255,0.15)', opacity: ease(t, WORK.a, 0.3)}}>
          <div style={{width: 18, height: 18, borderRadius: 99, background: '#FF4747', boxShadow: '0 0 14px #FF4747', opacity: 0.5 + 0.5 * Math.sin(t * 9)}} />
          <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 38, color: W}}>{hourLabel(9 + 12 * clamp((t - WORK.job) / (WORK.b - WORK.job)))}</span>
        </div>)}
        {Array.from({length: n}).map((_, i) => {
          const r = Math.floor(i / cols), c = i % cols;
          const inRow = r === rows - 1 ? n - r * cols : cols;
          const x = 70 + (box - (inRow * tw + (inRow - 1) * gap)) / 2 + c * (tw + gap);
          const born = stepAt(counts.findIndex((k) => k > i) === -1 ? 4 : Math.max(0, counts.findIndex((k) => k > i)));
          const k = popAt(t, born);
          const talk = i === Math.floor(t * 2.5) % n;
          return (
            <div key={i} style={{position: 'absolute', left: x, top: y0 + r * (th + gap), width: tw, height: th, borderRadius: 26, background: 'linear-gradient(180deg, #1C2420, #101512)',
              border: `${talk ? 5 : 2}px solid ${talk ? G1 : 'rgba(255,255,255,0.1)'}`, boxShadow: talk ? `0 0 30px rgba(59,224,106,0.4)` : 'none', boxSizing: 'border-box',
              display: 'flex', alignItems: 'center', justifyContent: 'center', scale: `${lerp(Math.min(1.04, k), 0.6, 1)}`, opacity: Math.min(1, k * 3)}}>
              <Person size={Math.min(tw, th) * 0.5} i={i} />
            </div>
          );
        })}
      </Scene>
    );
  }
  // D: one long day bar from 9 AM to 9 PM fills with meetings, back to back, no gaps
  const p = (j: number) => ease(t, meetAt(j), 0.18);
  const x0 = 90, bw = 900, seg = bw / MEETS.length;
  const head = clamp((t - WORK.job - 0.25) / (WORK.b - WORK.job - 0.5));
  return (
    <Scene t={t} w={WORK}>
      {at(540, 640, <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 210, letterSpacing: -6, whiteSpace: 'nowrap', ...GTEXT, filter: GLOW, opacity: ease(t, WORK.job, 0.3)}}>{hourLabel(9 + Math.floor(head * 12))}</span>)}
      <div style={{position: 'absolute', left: x0, top: 840, width: bw, height: 170, borderRadius: 28, background: 'rgba(255,255,255,0.06)', border: '2px solid rgba(255,255,255,0.14)', overflow: 'hidden', opacity: ease(t, WORK.a, 0.3)}}>
        {MEETS.map((_, j) => {
          const k = p(j);
          if (k <= 0) return null;
          return <div key={j} style={{position: 'absolute', left: j * seg + 3, top: 10, width: seg - 6, height: 150, borderRadius: 16, background: `linear-gradient(180deg, ${j % 2 ? '#2FCF62' : G1}, ${G2})`,
            boxShadow: `0 0 24px rgba(59,224,106,0.5)`, scale: `${lerp(k, 0.2, 1)} 1`, transformOrigin: '0% 50%'}} />;
        })}
      </div>
      {[['9 AM', x0], ['9 PM', x0 + bw]].map(([l, x]) => at(x as number, 1060, <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 38, color: 'rgba(255,255,255,0.6)', opacity: ease(t, WORK.a, 0.3)}}>{l}</span>, l as string))}
    </Scene>
  );
};
export const WORK_HIDE: Record<Opt, number[]> = {A: [12], B: [12], C: [], D: []};

// ---------- "She didn't even own a dumbbell. We started with resistance band in her own room." ----------
const DB: React.FC<{size: number; ghost?: boolean}> = ({size, ghost}) => (
  <svg width={size} height={size * 0.4} viewBox="0 0 600 240" style={{overflow: 'visible'}}>
    <defs>
      <linearGradient id="dbr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#4A5054" /><stop offset="0.35" stopColor="#2A2E31" /><stop offset="1" stopColor="#15181A" /></linearGradient>
      <linearGradient id="dbc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#F4F7F8" /><stop offset="0.45" stopColor="#A9B2B7" /><stop offset="1" stopColor="#555C61" /></linearGradient>
    </defs>
    {ghost ? (
      <g fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth={6} strokeDasharray="18 14">
        <rect x={40} y={20} width={110} height={200} rx={28} /><rect x={450} y={20} width={110} height={200} rx={28} /><rect x={150} y={102} width={300} height={36} rx={14} />
      </g>
    ) : (
      <g>
        <rect x={150} y={102} width={300} height={36} rx={14} fill="url(#dbc)" />
        {Array.from({length: 14}).map((_, i) => <line key={i} x1={220 + i * 12} y1={106} x2={220 + i * 12} y2={134} stroke="rgba(0,0,0,0.25)" strokeWidth={3} />)}
        {[40, 450].map((x) => (
          <g key={x}>
            <rect x={x} y={20} width={110} height={200} rx={28} fill="url(#dbr)" stroke="rgba(59,224,106,0.55)" strokeWidth={3} />
            <rect x={x + 14} y={34} width={18} height={172} rx={9} fill="rgba(255,255,255,0.14)" />
          </g>
        ))}
        {[150, 426].map((x) => <rect key={x} x={x} y={84} width={24} height={72} rx={7} fill="url(#dbc)" />)}
      </g>
    )}
  </svg>
);
const DB_END = HOME.band - 0.25;
const DbOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  const gone = ease(t, DB_END, 0.3);
  const vis = 1 - gone;
  if (vis <= 0) return null;
  if (o === 'A') {
    // giant outlined DUMBBELL, a red line strikes through it
    const s = ease(t, 24.12 + 0.12, 0.28);
    return (
      <AbsoluteFill style={{opacity: vis}}>
        {at(540, 640, <Small t={t} at={23.24} text="She didn't even own a" size={56} color="rgba(255,255,255,0.85)" />)}
        <div style={{position: 'absolute', left: 0, right: 0, top: 720, display: 'flex', justifyContent: 'center'}}>
          <div style={{position: 'relative', opacity: ease(t, 24.06, 0.3), scale: `${lerp(ease(t, 24.06, 0.4), 1.15, 1)}`}}>
            <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 148, lineHeight: 1, letterSpacing: -3, color: 'transparent', WebkitTextStroke: `5px ${s > 0.5 ? 'rgba(255,255,255,0.45)' : W}`}}>DUMBBELL</div>
            <div style={{position: 'absolute', left: -24, top: '46%', height: 24, borderRadius: 12, background: '#FF4747', width: `calc(${s * 100}% + 48px)`, boxShadow: '0 0 24px rgba(255,71,71,0.6)'}} />
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  if (o === 'B') {
    // an empty dumbbell rack: ghost outlines where her dumbbells would be
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          {[760, 1080].map((y, r) => (
            <g key={y} opacity={ease(t, HOME.a + r * 0.1, 0.4)}>
              <rect x={100} y={y} width={880} height={22} rx={11} fill="#3A4044" />
              <rect x={100} y={y} width={880} height={6} rx={3} fill="rgba(255,255,255,0.3)" />
              {[140, 950].map((x) => <rect key={x} x={x - 12} y={y} width={24} height={1260 - y} fill="#2A2F32" />)}
            </g>
          ))}
        </svg>
        {[0, 1].map((r) => [0, 1, 2].map((c) => {
          const i = r * 3 + c;
          const k = ease(t, HOME.a + 0.2 + i * 0.12, 0.4);
          return <div key={i} style={{position: 'absolute', left: 120 + c * 285, top: (r ? 1080 : 760) - 118, opacity: k * (0.7 + 0.3 * Math.sin(t * 4 + i))}}><DB size={270} ghost /></div>;
        }))}
        {at(540, 520, <GreenPill t={t} at={24.12} text="0" size={130} />)}
      </AbsoluteFill>
    );
  }
  if (o === 'C') {
    // a counter rolls down to 0
    const p = ease(t, HOME.a + 0.2, 24.12 - HOME.a - 0.1);
    const v = Math.round(lerp(p, 5, 0));
    const done = t >= 24.12;
    return (
      <AbsoluteFill style={{opacity: vis}}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 380, display: 'flex', justifyContent: 'center'}}><In3D t={t} at={HOME.a + 0.05}><DB size={420} /></In3D></div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 640, display: 'flex', justifyContent: 'center', filter: GLOW}}>
          <span key={v} style={{fontFamily: MONT, fontWeight: 900, fontSize: 520, lineHeight: 1, letterSpacing: -10, fontVariantNumeric: 'tabular-nums', ...(done ? GTEXT : {color: W}), scale: `${done ? lerp(Math.min(1.08, popAt(t, 24.12)), 1.2, 1) : 1}`, display: 'inline-block'}}>{v}</span>
        </div>
        {at(540, 1250, <Small t={t} at={HOME.a + 0.15} text="dumbbells" size={64} color="rgba(255,255,255,0.8)" />)}
      </AbsoluteFill>
    );
  }
  // D: a dumbbell in a spotlight dissolves into green dust and leaves the floor empty
  const d = ease(t, 24.12 + 0.05, 0.9);
  return (
    <AbsoluteFill style={{opacity: vis}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 380px 640px at 50% 52%, rgba(255,255,255,0.13), rgba(255,255,255,0) 70%)', opacity: ease(t, HOME.a, 0.4)}} />
      <div style={{position: 'absolute', left: 540 - 300, top: 1200, width: 600, height: 70, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(255,255,255,0.18), rgba(255,255,255,0))', opacity: ease(t, HOME.a, 0.4)}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 990, display: 'flex', justifyContent: 'center', opacity: 1 - d, filter: d > 0 ? `blur(${d * 14}px)` : undefined, translate: `0 ${-d * 60}px`}}>
        <In3D t={t} at={HOME.a + 0.05}><DB size={560} /></In3D>
      </div>
      {d > 0 && d < 1 ? Array.from({length: 46}).map((_, i) => {
        const sx = 300 + ((i * 97) % 480), sy = 1020 + ((i * 53) % 200);
        const life = clamp(d * 1.4 - (i % 7) * 0.05);
        return <div key={i} style={{position: 'absolute', left: sx + Math.sin(i) * 60 * life, top: sy - life * (300 + (i % 5) * 80), width: 10, height: 10, borderRadius: 9, background: G1, boxShadow: `0 0 12px ${G1}`, opacity: (1 - life) * Math.min(1, life * 6)}} />;
      }) : null}
    </AbsoluteFill>
  );
};
export const DB_HIDE: Record<Opt, number[]> = {A: [16], B: [], C: [16], D: []};

const BAND_AT = HOME.band - 0.1;
const ROOM_AT = 26.24;
const LoopBand: React.FC<{w: number; h: number; s: number}> = ({w, h, s}) => (
  <svg width={w + 80} height={h + 80} style={{overflow: 'visible', display: 'block'}}>
    <ellipse cx={(w + 80) / 2} cy={(h + 80) / 2} rx={(w / 2) * s} ry={(h / 2) * (2 - s) * 0.9} fill="none" stroke={G1} strokeWidth={30} style={{filter: `drop-shadow(0 0 22px ${G1})`}} />
    <ellipse cx={(w + 80) / 2} cy={(h + 80) / 2} rx={(w / 2) * s} ry={(h / 2) * (2 - s) * 0.9} fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth={6} />
  </svg>
);
const BandOpt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (t < BAND_AT - 0.02) return null;
  const k = ease(t, BAND_AT, 0.4);
  const st = 1 + 0.16 * Math.sin((t - BAND_AT) * 6) * Math.exp(-(t - BAND_AT) * 0.4);
  if (o === 'A') {
    // RESISTANCE BAND, with the words stretching like a band
    return (
      <AbsoluteFill>
        {['RESISTANCE', 'BAND'].map((wd, i) => {
          const a0 = i ? 25.88 : 25.34;
          const q = ease(t, a0 - 0.05, 0.35);
          const sx = 1 + 0.22 * Math.sin((t - a0) * 7) * Math.exp(-(t - a0) * 1.2) * (q > 0 ? 1 : 0);
          return <div key={wd} style={{position: 'absolute', left: 0, right: 0, top: i ? 860 : 680, display: 'flex', justifyContent: 'center', filter: GLOW, opacity: q, scale: `${sx * lerp(q, 0.6, 1)} ${lerp(q, 0.6, 1) / Math.sqrt(sx)}`}}>
            <span style={{fontFamily: MONT, fontWeight: 900, fontSize: i ? 230 : 150, letterSpacing: -4, lineHeight: 1, ...GTEXT}}>{wd}</span>
          </div>;
        })}
        <div style={{position: 'absolute', left: 0, right: 0, top: 1150, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 18}}>
          {t >= ROOM_AT - 0.05 ? <In3D t={t} at={ROOM_AT}><Emoji name="house" size={90} /></In3D> : null}
          <Small t={t} at={ROOM_AT + 0.05} text="in her own room" size={60} />
        </div>
      </AbsoluteFill>
    );
  }
  if (o === 'B') {
    // a glowing band loop stretches and snaps, then a house draws round it
    const house = ease(t, ROOM_AT, 0.7);
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, right: 0, top: 770, display: 'flex', justifyContent: 'center', opacity: k, scale: `${lerp(k, 0.5, 1)}`}}><LoopBand w={480} h={300} s={st} /></div>
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          <path d="M170 700 L540 400 L910 700 L910 1260 L170 1260 Z" fill="none" stroke="rgba(255,255,255,0.85)" strokeWidth={14} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - house} />
        </svg>
      </AbsoluteFill>
    );
  }
  if (o === 'C') {
    // Ruchika cut out, with the band stretching round her like a ring
    const ring = (front: boolean) => (
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        <path d={front ? `M${540 - 280 * st} 900 A ${280 * st} 80 0 0 0 ${540 + 280 * st} 900` : `M${540 - 280 * st} 900 A ${280 * st} 80 0 0 1 ${540 + 280 * st} 900`}
          fill="none" stroke={front ? G1 : '#0E8C33'} strokeWidth={26} strokeLinecap="round" style={{filter: front ? `drop-shadow(0 0 18px ${G1})` : undefined}} opacity={k} />
      </svg>
    );
    return (
      <AbsoluteFill>
        {ring(false)}
        <div style={{position: 'absolute', left: 540 - 195, top: 320, width: 390, height: 1007, opacity: k, translate: `0 ${(1 - k) * 60}px`}}>
          <Img src={staticFile('ruchika/ruchika_cut.png')} style={{width: '100%', height: '100%', objectFit: 'contain', filter: OUTLINE}} />
        </div>
        {ring(true)}
        <div style={{position: 'absolute', left: 0, right: 0, top: 1355, display: 'flex', justifyContent: 'center'}}>
          {t >= ROOM_AT - 0.05 ? <div style={{display: 'flex', alignItems: 'center', gap: 14, padding: '14px 30px', borderRadius: 999, background: 'rgba(255,255,255,0.1)', border: '2px solid rgba(255,255,255,0.2)', ...blurIn(ease(t, ROOM_AT, 0.35))}}>
            <Emoji name="house" size={56} /><span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 42, color: W}}>Home workouts</span>
          </div> : null}
        </div>
      </AbsoluteFill>
    );
  }
  // D: her room draws itself in lines, a mat lands on the floor, the band glows on it
  const r = ease(t, BAND_AT - 0.05, 0.9);
  const mat = ease(t, ROOM_AT - 0.2, 0.4);
  const line = {fill: 'none', stroke: 'rgba(255,255,255,0.8)', strokeWidth: 8, strokeLinejoin: 'round' as const, pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - r};
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        <path d="M540 1300 L130 1060 L130 460 L540 700 Z" {...line} />
        <path d="M540 1300 L950 1060 L950 460 L540 700 Z" {...line} />
        <path d="M540 700 L540 1300" {...line} />
        <path d="M220 760 L380 852 L380 1010 L220 918 Z" {...line} stroke="rgba(255,255,255,0.5)" />
        <path d={`M${540} 1180 L${740} 1063 L${600} 982 L${400} 1099 Z`} fill={G2} opacity={mat * 0.85} style={{filter: `drop-shadow(0 0 30px rgba(59,224,106,0.5))`}} />
      </svg>
      <div style={{position: 'absolute', left: 570 - 150, top: 1000, opacity: mat, scale: `${lerp(mat, 0.4, 1)}`}}>
        <svg width={300} height={140} style={{overflow: 'visible'}}><ellipse cx={150} cy={70} rx={110 * st} ry={34 * (2 - st)} fill="none" stroke={W} strokeWidth={14} style={{filter: `drop-shadow(0 0 14px ${G1})`}} /></svg>
      </div>
    </AbsoluteFill>
  );
};
export const BAND_HIDE: Record<Opt, number[]> = {A: [17, 18], B: [], C: [], D: []};
const HomeScene: React.FC<{t: number; db: Opt; band: Opt}> = ({t, db, band}) => (
  <Scene t={t} w={HOME}>
    <DbOpt t={t} o={db} />
    <BandOpt t={t} o={band} />
  </Scene>
);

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
const L2 = [
  {at: 47.13, lines: ['Full-time', 'HR job'], src: '', icon: 'briefcase'},
  {at: 48.73, lines: ['Travelling'], src: 'ruchika/life_surf.jpg', pos: '45% 50%'},
  {at: 49.19, lines: ['Eating out'], src: 'ruchika/life_night.jpg', pos: '50% 40%'},
  {at: 51.17, lines: ['Favourite', 'foods'], src: 'ruchika/life_concert.jpg', pos: '50% 50%'},
  {at: 52.33, lines: ['& drinks'], src: 'ruchika/life_drink.jpg', pos: '50% 35%'},
];
const LIFE_PICS = ['ruchika/life_night.jpg', 'ruchika/life_surf.jpg', 'ruchika/life_concert.jpg', 'ruchika/life_beach.jpg', 'ruchika/life_drink.jpg'];
const l2Cur = (t: number) => L2.filter((b) => t >= b.at - 0.05).length - 1;
const lineSize = (s: string) => Math.min(190, 930 / (s.length * 0.66));
/** the current beat's words, big and green, swapping with a blur */
const L2Words: React.FC<{t: number; y: number; fill?: (i: number) => React.CSSProperties; scaleK?: number}> = ({t, y, fill, scaleK = 1}) => {
  const i = l2Cur(t);
  if (i < 0) return null;
  // "& drinks" joins "Favourite foods" instead of replacing it
  const shown = i === 4 ? [3, 4] : [i];
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      {shown.flatMap((j) => L2[j].lines.map((ln, n) => {
        const p = ease(t, L2[j].at - 0.05, 0.35);
        const outP = j < 4 && i > j && i !== 4 ? 1 : 0;
        const size = lineSize(ln) * scaleK * (j === 4 ? 0.7 : 1);
        return (
          <div key={`${j}${n}`} style={{filter: GLOW, opacity: p * (1 - outP)}}>
            <div style={{fontFamily: MONT, fontWeight: 900, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 1, whiteSpace: 'nowrap', ...(fill ? fill(j) : GTEXT),
              translate: `0 ${(1 - p) * 30}px`, scale: `${lerp(p, 1.12, 1)}`, filter: p < 1 ? `blur(${(1 - p) * 14}px)` : undefined}}>{ln}</div>
          </div>
        );
      }))}
    </div>
  );
};
const Life2Opt: React.FC<{t: number; o: Opt}> = ({t, o}) => {
  if (o === 'A') {
    // her photos stream out of depth around the centre (the landing video's 2022 tunnel), words in the middle
    const N = 26;
    return (
      <Scene t={t} w={LIFE2}>
        <AbsoluteFill style={{perspective: 900, perspectiveOrigin: '50% 46%'}}>
          {Array.from({length: N}).map((_, i) => {
            const ang = (i / N) * Math.PI * 2 + i * 0.9;
            const z = ((t - LIFE2.a) * 620 + i * 130) % (N * 130) - (N * 130 - 500);
            const k = 900 / Math.max(60, 900 - z);
            const px = 540 + Math.cos(ang) * 470 * k, py = 880 + Math.sin(ang) * 700 * k;
            const gap = Math.max(Math.abs(px - 540) - (470 + 150 * k), Math.abs(py - 880) - (230 + 190 * k));
            const op = clamp((z + 1100) / 500) * clamp((560 - z) / 300) * tween(t, LIFE2.a, 0.4) * clamp(gap / 70);
            return (
              <div key={i} style={{position: 'absolute', left: 540 - 150 + Math.cos(ang) * 470, top: 880 - 190 + Math.sin(ang) * 700, transform: `translateZ(${z}px)`, opacity: op}}>
                <Img src={staticFile(LIFE_PICS[i % LIFE_PICS.length])} style={{width: 300, height: 380, objectFit: 'cover', borderRadius: 20, display: 'block', border: '5px solid rgba(255,255,255,0.9)', boxSizing: 'border-box'}} />
              </div>
            );
          })}
        </AbsoluteFill>
        <div style={{position: 'absolute', left: 540 - 560, top: 880 - 320, width: 1120, height: 640, borderRadius: 999, background: 'radial-gradient(closest-side, rgba(3,8,6,0.97) 55%, rgba(3,8,6,0.8) 75%, rgba(3,8,6,0) 100%)'}} />
        <L2Words t={t} y={760} />
      </Scene>
    );
  }
  if (o === 'B') {
    // each word is cut out of her photo from that moment, over a soft blurred copy of it
    const i = l2Cur(t);
    const bg = i >= 1 ? L2[i].src : '';
    return (
      <Scene t={t} w={LIFE2}>
        {bg ? <AbsoluteFill key={bg} style={{opacity: 0.18 * ease(t, L2[i].at - 0.05, 0.4)}}><Img src={staticFile(bg)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(28px)', scale: '1.15'}} /></AbsoluteFill> : null}
        {i === 0 ? at(540, 560, <In3D t={t} at={L2[0].at}><Emoji name="briefcase" size={200} /></In3D>) : null}
        <L2Words t={t} y={700} scaleK={1.2} fill={(j) => j === 0 ? GTEXT : {backgroundImage: `url(${staticFile(L2[j].src.replace('.jpg', '_bright.jpg'))})`, backgroundSize: '100% auto', backgroundPosition: `50% ${40 + Math.sin(t) * 10}%`,
          WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', WebkitTextStroke: '4px #3BE06A'}} />
      </Scene>
    );
  }
  if (o === 'C') {
    // Ruchika in the middle, her photos orbiting her on a tilted ring
    const n = LIFE_PICS.length;
    const ring = LIFE_PICS.map((src, j) => {
      const a = (j / n) * Math.PI * 2 + (t - LIFE2.a) * 0.9;
      return {src, x: 540 + Math.cos(a) * 400, y: 780 + Math.sin(a) * 150, d: Math.sin(a), j};
    });
    const pic = (r: (typeof ring)[number]) => {
      const s = lerp((r.d + 1) / 2, 0.55, 1);
      return <div key={r.j} style={{position: 'absolute', left: r.x - 130 * s, top: r.y - 165 * s, width: 260 * s, height: 330 * s, borderRadius: 22 * s, overflow: 'hidden', border: `${6 * s}px solid ${W}`,
        boxShadow: '0 20px 40px -14px rgba(0,0,0,0.9)', opacity: ease(t, LIFE2.a + 0.1 + r.j * 0.1, 0.4) * lerp((r.d + 1) / 2, 0.45, 1)}}>
        <Img src={staticFile(r.src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 40%'}} /></div>;
    };
    const k = ease(t, LIFE2.a, 0.5);
    return (
      <Scene t={t} w={LIFE2}>
        {ring.filter((r) => r.d < 0).map(pic)}
        <div style={{position: 'absolute', left: 540 - 170, top: 300, width: 340, height: 880, opacity: k, translate: `0 ${(1 - k) * 50}px`}}>
          <Img src={staticFile('ruchika/ruchika_cut.png')} style={{width: '100%', height: '100%', objectFit: 'contain', filter: OUTLINE}} />
        </div>
        {ring.filter((r) => r.d >= 0).map(pic)}
        <L2Words t={t} y={1190} scaleK={0.62} />
      </Scene>
    );
  }
  // D: full-screen photo cuts, one per beat, with the word over each
  const i = l2Cur(t);
  const shot = i >= 1 ? L2[i] : null;
  const pre = i < 0;
  const flash = i >= 1 ? 1 - tween(t, L2[i].at - 0.05, 0.2, EASE_OUT) : 0;
  return (
    <Scene t={t} w={LIFE2}>
      {pre ? <AbsoluteFill><Img src={staticFile('ruchika/life_beach.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 45%', scale: `${lerp(clamp((t - LIFE2.a) / 3), 1.08, 1)}`}} /></AbsoluteFill> : null}
      {shot ? <AbsoluteFill><Img src={staticFile(shot.src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: shot.pos, scale: `${lerp(clamp((t - shot.at) / 3), 1.08, 1)}`}} /></AbsoluteFill> : null}
      {pre || shot ? <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.6) 62%, rgba(0,0,0,0.85) 100%)'}} /> : null}
      {i === 0 ? at(540, 600, <In3D t={t} at={L2[0].at}><Emoji name="briefcase" size={220} /></In3D>) : null}
      <L2Words t={t} y={i === 0 ? 760 : 1080} />
      {flash > 0 ? <AbsoluteFill style={{background: W, opacity: flash * 0.8}} /> : null}
    </Scene>
  );
};
export const LIFE2_HIDE = [32, 33, 34, 35];

export type RuchikaOpts = {layer?: 'all' | 'behind' | 'front' | 'top'; work?: Opt; db?: Opt; band?: Opt; u60?: Opt; life?: Opt};
export const RuchikaReel: React.FC<RuchikaOpts> = ({layer = 'all', work = 'A', db = 'A', band = 'A', u60 = 'A', life = 'A'}) => {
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
      <HomeScene t={t} db={db} band={band} />
      <BARoll t={t} />
      <U60Opt t={t} o={u60} />
      <Life2Opt t={t} o={life} />
    </>
  );
  const top = (
    <>
      <LpSubs t={t} where="top" hide={[...(u60 === 'A' ? [29] : []), ...WORK_HIDE[work], ...DB_HIDE[db], ...BAND_HIDE[band], ...LIFE2_HIDE]} />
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
