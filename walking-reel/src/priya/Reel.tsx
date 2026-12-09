import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import {ANTON, popAt} from '../series/kit2';
import {GROT} from '../ads/extras';
import captions from './captions.json';
import timemap from './timemap.json';
import words from './words.json';

/**
 * Priya case study (9:16, ~85 s, no music). Style after the reference: minimal small subtitles, small white line
 * icons drawing in beside the speaker, a purple light-flare transition, before/after pairs popping in around her
 * with curved arrows, plus her proof: WhatsApp messages, gym clip, and her own words from the call.
 */
export const PRIYA_FRAMES = (timemap as {frames: number}).frames;
export const FPS = 30;
const W = '#FFFFFF';
export const S0 = 53.62;
export const G = 11.2;
export const O = (t: number) => (t < S0 ? t : t + G); // source -> output seconds
export const clamp = (x: number) => Math.max(0, Math.min(1, x));
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.25) => (t < a || t > b + fo ? 0 : Math.min(tween(t, a, fi, EASE_OUT), 1 - tween(t, b, fo, EASE_IN)));

// ------------------------------------------------------------------------------------------------
// Timeline (source seconds unless noted)
// ------------------------------------------------------------------------------------------------
const FLARES = [O(27.1), S0 - 0.2, S0 + G - 0.25, O(68.2)]; // output seconds
export const TEST = {a: S0, b: S0 + G}; // testimonial window (output)
export const BA = {a: O(56.0), b: O(61.0), p2: O(58.27)};
type Icon = {at: number; end: number; k: string; x: number; y: number};
const ICONS: Icon[] = [
  {at: 2.2, end: 3.0, k: 'pot', x: 450, y: 250},
  {at: 3.07, end: 4.35, k: 'clock', x: 450, y: 250},
  {at: 4.43, end: 6.6, k: 'plane', x: 450, y: 250},
  {at: 7.29, end: 10.9, k: 'tape', x: 450, y: 250},
  {at: 11.74, end: 12.7, k: 'plane', x: 450, y: 250},
  {at: 14.04, end: 15.9, k: 'pin', x: 450, y: 250},
  {at: 17.77, end: 18.7, k: 'plate', x: 450, y: 250},
  {at: 21.43, end: 26.8, k: 'calendar', x: 450, y: 250},
  {at: 35.77, end: 37.85, k: 'hotel', x: 190, y: 250},
  {at: 36.33, end: 37.85, k: 'globe', x: 450, y: 250},
  {at: 37.09, end: 37.85, k: 'plane', x: 710, y: 250},
  {at: 49.51, end: 53.3, k: 'sugar', x: 450, y: 250},
];
type Shot = {at: number; end: number; src: string; w: number; y: number; rot: number};
export const CHATS: Shot[] = [
  {at: 41.77, end: 44.35, src: 'priya/chat_2kg_hd.png', w: 680, y: 120, rot: 0},
  {at: 53.84, end: 55.95, src: 'priya/chat_6kg_hd.png', w: 400, y: 110, rot: 0},
];

// gentle push-in per section, reset at each flare
const SECTIONS = [0, 27.2, 41.77, 53.84, 68.31, 99];
const zoomAt = (src: number) => {
  let i = 0;
  while (i < SECTIONS.length - 1 && src >= SECTIONS[i + 1]) i++;
  const a = SECTIONS[i], b = Math.min(SECTIONS[i + 1], 74.2);
  return lerp(clamp((src - a) / (b - a)), 1.0, 1.07);
};

// ------------------------------------------------------------------------------------------------
// Her footage, split around the testimonial gap
// ------------------------------------------------------------------------------------------------
export const COACH = {at: O(71.82), sub: O(69.9)};
export const BehindCoach: React.FC<{t: number; color?: string; stroke?: number}> = ({t, color = '#16141C', stroke = 0}) => {
  if (t < COACH.at - 0.05) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 545, display: 'flex', justifyContent: 'center', gap: 6}}>
      {'COACH'.split('').map((ch, i) => {
        const p = tween(t, COACH.at + i * 0.05, 0.4, EASE_OUT);
        return (
          <span key={i} style={{fontFamily: ANTON, fontSize: 330, lineHeight: 1, color, ...(stroke ? {WebkitTextStroke: `${stroke}px #050505`, paintOrder: 'stroke fill'} : {}), opacity: Math.min(1, p * 2), translate: `0 ${lerp(p, 160, 0)}px`, display: 'inline-block'}}>{ch}</span>
        );
      })}
    </div>
  );
};

const Her: React.FC<{t: number; part?: 'all' | 'behind' | 'subject'}> = ({t, part = 'all'}) => {
  const src = t < S0 ? t : t >= S0 + G ? t - G : S0;
  const ba = Math.max(win(t, BA.a, BA.b, 0.35, 0.35));
  if (part !== 'all') {
    // HDR export layers: the word behind her, or her cut-out (its alpha is the matte), with her camera move
    return (
      <AbsoluteFill style={{scale: `${zoomAt(src)}`, transformOrigin: '540px 1000px'}}>
        {part === 'behind' ? <BehindCoach t={t} /> : t >= COACH.at - 0.05 ? (
          <Sequence from={Math.round(COACH.sub * FPS)} layout="none">
            <AbsoluteFill>
              <OffthreadVideo src={staticFile('priya/subject_end.webm')} transparent muted style={{width: 1080, height: 1920}} />
            </AbsoluteFill>
          </Sequence>
        ) : null}
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{scale: `${zoomAt(src)}`, transformOrigin: '540px 1000px', filter: ba ? `blur(${ba * 10}px) brightness(${1 - ba * 0.35})` : undefined}}>
      <Sequence durationInFrames={Math.round(S0 * FPS)} layout="none">
        <OffthreadVideo src={staticFile('priya/footage_1080.mp4')} muted style={{width: 1080, height: 1920}} />
      </Sequence>
      <Sequence from={Math.round((S0 + G) * FPS)} layout="none">
        <OffthreadVideo src={staticFile('priya/footage_1080.mp4')} startFrom={Math.round(S0 * FPS)} muted style={{width: 1080, height: 1920}} />
      </Sequence>
      <BehindCoach t={t} />
      {t >= COACH.at - 0.05 ? (
        <Sequence from={Math.round(COACH.sub * FPS)} layout="none">
          <AbsoluteFill>
            <OffthreadVideo src={staticFile('priya/subject_end.webm')} transparent muted style={{width: 1080, height: 1920}} />
          </AbsoluteFill>
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// White line icons (drawn in)
// ------------------------------------------------------------------------------------------------
const PATHS: Record<string, string[]> = {
  plane: ['M32 4 C35 4 36 8 36 12 V24 L58 36 V42 L36 36 V50 L44 56 V60 L32 57 L20 60 V56 L28 50 V36 L6 42 V36 L28 24 V12 C28 8 29 4 32 4 Z'],
  pot: ['M12 26 H52 V48 Q52 54 46 54 H18 Q12 54 12 48 Z', 'M6 26 H58', 'M26 20 Q32 12 38 20', 'M8 8 L56 58'],
  clock: ['M32 6 A26 26 0 1 1 31.9 6 Z', 'M32 18 V33 L42 40'],
  tape: ['M8 22 H56 V42 H8 Z', 'M16 22 V30', 'M24 22 V34', 'M32 22 V30', 'M40 22 V34', 'M48 22 V30'],
  pin: ['M32 58 C20 40 14 32 14 24 A18 18 0 1 1 50 24 C50 32 44 40 32 58 Z', 'M32 17 A7 7 0 1 1 31.9 17 Z'],
  plate: ['M32 14 A22 22 0 1 1 31.9 14 Z', 'M32 24 A12 12 0 1 1 31.9 24 Z', 'M28 31 Q28 26 32 26 Q37 26 36 31 Q35 34 32 35 V38', 'M32 41 V42'],
  calendar: ['M8 14 H56 V56 H8 Z', 'M8 26 H56', 'M20 8 V18', 'M44 8 V18', 'M18 36 H24', 'M30 36 H36', 'M42 36 H48', 'M18 46 H24', 'M30 46 H36'],
  hotel: ['M14 58 V10 H50 V58', 'M6 58 H58', 'M22 20 H28', 'M36 20 H42', 'M22 30 H28', 'M36 30 H42', 'M22 40 H28', 'M36 40 H42', 'M28 58 V48 H36 V58'],
  globe: ['M32 6 A26 26 0 1 1 31.9 6 Z', 'M6 32 H58', 'M32 6 Q16 32 32 58', 'M32 6 Q48 32 32 58', 'M10 18 H54', 'M10 46 H54'],
  sugar: ['M16 24 L32 16 L48 24 V44 L32 52 L16 44 Z', 'M16 24 L32 32 L48 24', 'M32 32 V52', 'M8 8 L56 58'],
  chat: ['M8 12 H56 V42 H30 L18 54 V42 H8 Z', 'M18 24 H46', 'M18 32 H38'],
};
const IconView: React.FC<{t: number; ic: Icon}> = ({t, ic}) => {
  const a = O(ic.at), b = O(ic.end);
  if (t < a - 0.02 || t > b + 0.3) return null;
  const d = tween(t, a, 0.6, EASE_OUT);
  const o = 1 - tween(t, b, 0.3, EASE_IN);
  return (
    <svg width={190} height={190} viewBox="0 0 64 64" style={{position: 'absolute', left: ic.x - 5, top: ic.y, opacity: o, scale: `${lerp(Math.min(1, d * 1.6), 0.8, 1)}`, filter: 'drop-shadow(0 0 10px rgba(255,255,255,0.9))'}}>
      {PATHS[ic.k].map((p, i) => (
        <path key={i} d={p} fill="none" stroke="#1E1B26" strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      ))}
    </svg>
  );
};

// ------------------------------------------------------------------------------------------------
// Photo / clip cards
// ------------------------------------------------------------------------------------------------
/** Her Qatar Airways photo, full screen, on "cabin crew". */
export const Polaroid: React.FC<{t: number}> = ({t}) => {
  const a = O(1.0), b = O(3.0);
  if (t < a || t > b + 0.25) return null;
  const k = tween(t, a, 0.25, EASE_OUT);
  const o = 1 - tween(t, b, 0.25, EASE_IN);
  return (
    <AbsoluteFill style={{opacity: Math.min(k, o)}}>
      <Img src={staticFile('priya/qatar.jpg')} style={{width: 1080, height: 1920, objectFit: 'cover', objectPosition: '50% 35%', transformOrigin: '50% 20%', scale: `${lerp(clamp((t - a) / 2.2), 1.36, 1.42)}`}} />
    </AbsoluteFill>
  );
};

export const Chat: React.FC<{t: number; s: Shot}> = ({t, s}) => {
  const a = O(s.at), b = O(s.end);
  if (t < a || t > b + 0.3) return null;
  const k = popAt(t, a);
  const o = 1 - tween(t, b, 0.3, EASE_IN);
  return (
    <div style={{position: 'absolute', left: (1080 - s.w) / 2, top: s.y, width: s.w, borderRadius: 26, overflow: 'hidden', boxShadow: '0 26px 50px -18px rgba(0,0,0,0.7)',
      scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3) * o, translate: `0 ${lerp(Math.min(1, k), 40, 0)}px`}}>
      <Img src={staticFile(s.src)} style={{width: '100%', display: 'block'}} />
    </div>
  );
};

/** Her gym clip, full screen, on "whatever gym her layover had". */
export const Gym: React.FC<{t: number}> = ({t}) => {
  const a = O(37.91), b = O(41.6);
  if (t < a || t > b + 0.25) return null;
  const k = tween(t, a, 0.25, EASE_OUT);
  const o = 1 - tween(t, b, 0.25, EASE_IN);
  return (
    <AbsoluteFill style={{opacity: Math.min(k, o)}}>
      <Sequence from={Math.round(a * FPS)} layout="none">
        <OffthreadVideo src={staticFile('priya/gym.mp4')} startFrom={30} muted style={{width: 1080, height: 1920, objectFit: 'cover', scale: `${lerp(clamp((t - a) / 3.7), 1.0, 1.06)}`}} />
      </Sequence>
    </AbsoluteFill>
  );
};

/** Wall of her appreciation messages, popping in one by one (Bhavika keeps talking underneath). */
export const WALL = {a: O(61.0), b: O(68.2)};
const MSGS = [
  {src: 'priya/m1.png', x: 60, y: 110, w: 460},
  {src: 'priya/m3.png', x: 560, y: 90, w: 460},
  {src: 'priya/m2.png', x: 80, y: 640, w: 460},
  {src: 'priya/m5.png', x: 580, y: 600, w: 420},
  {src: 'priya/m4.png', x: 80, y: 900, w: 330},
  {src: 'priya/chat_abs.png', x: 470, y: 1030, w: 560},
];
const Wall: React.FC<{t: number}> = ({t}) => {
  if (t < WALL.a - 0.05 || t > WALL.b + 0.3) return null;
  const bg = Math.min(tween(t, WALL.a, 0.3, EASE_OUT), 1 - tween(t, WALL.b, 0.3, EASE_IN));
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(10,10,14,0.62)', backdropFilter: 'blur(14px)', opacity: bg}} />
      {MSGS.map((m, i) => {
        const at = WALL.a + 0.25 + i * 1.0;
        if (t < at) return null;
        const k = popAt(t, at);
        return (
          <div key={m.src} style={{position: 'absolute', left: m.x, top: m.y, width: m.w, borderRadius: 22, overflow: 'hidden', boxShadow: '0 24px 50px -16px rgba(0,0,0,0.8)',
            opacity: Math.min(1, k * 3) * (1 - tween(t, WALL.b, 0.3, EASE_IN)), scale: `${lerp(Math.min(1.04, k), 0.7, 1)}`, translate: `0 ${lerp(Math.min(1, k), 40, 0)}px`}}>
            <Img src={staticFile(m.src)} style={{width: '100%', display: 'block'}} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Her own words from the call: the iPad recording on a soft, dark backdrop. */
export const Testimonial: React.FC<{t: number}> = ({t}) => {
  if (t < TEST.a - 0.05 || t > TEST.b + 0.05) return null;
  const k = tween(t, TEST.a, 0.45, EASE_OUT);
  return (
    <AbsoluteFill style={{background: '#0E0C14'}}>
      <Sequence from={Math.round(TEST.a * FPS)} layout="none">
        <AbsoluteFill style={{filter: 'blur(40px) brightness(0.45)', scale: '1.4'}}>
          <OffthreadVideo src={staticFile('priya/testimonial.mp4')} startFrom={3} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
        <div style={{position: 'absolute', left: 40, top: 560, width: 1000, height: 708, borderRadius: 30, overflow: 'hidden', boxShadow: '0 30px 70px -20px rgba(0,0,0,0.8)', scale: `${lerp(k, 0.92, 1)}`, opacity: k}}>
          <OffthreadVideo src={staticFile('priya/testimonial.mp4')} startFrom={3} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
      </Sequence>
      <div style={{position: 'absolute', left: 0, right: 0, top: 440, display: 'flex', justifyContent: 'center', opacity: tween(t, TEST.a + 0.3, 0.4)}}>
        <span style={{padding: '10px 22px', borderRadius: 999, background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)', fontFamily: GROT, fontWeight: 700, fontSize: 32, color: W}}>Priya, in her own words</span>
      </div>
    </AbsoluteFill>
  );
};

/** Before / after pairs pop in around her with a curved arrow (reference 0:22). */
const Arrow: React.FC<{x: number; y: number; t: number; at: number}> = ({x, y, t, at}) => {
  const d = tween(t, at, 0.5, EASE_OUT);
  return (
    <svg width={140} height={90} viewBox="0 0 140 90" style={{position: 'absolute', left: x, top: y}}>
      <path d="M10 70 Q70 -10 128 52" fill="none" stroke={W} strokeWidth={6} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      <path d="M110 50 L128 54 L126 34" fill="none" stroke={W} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" opacity={d > 0.9 ? 1 : 0} />
    </svg>
  );
};
const Photo: React.FC<{t: number; at: number; src: string; x: number; y: number; w: number; h: number; label: string; rot: number; tag?: boolean}> = ({t, at, src, x, y, w, h, label, rot, tag}) => {
  const k = popAt(t, at);
  const o = 1 - tween(t, BA.b, 0.35, EASE_IN);
  if (t < at) return null;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, scale: `${lerp(Math.min(1.05, k), 0.5, 1)}`, opacity: Math.min(1, k * 3) * o, translate: `0 ${lerp(Math.min(1, k), 60, 0)}px`}}>
      <div style={{position: 'relative', width: w, height: h, borderRadius: 18, overflow: 'hidden', border: `4px solid ${W}`, boxShadow: '0 22px 44px -14px rgba(0,0,0,0.7)'}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        {tag ? <div style={{position: 'absolute', left: 16, top: 16, padding: '4px 12px', borderRadius: 8, background: 'rgba(0,0,0,0.55)', fontFamily: GROT, fontWeight: 800, fontSize: 24, letterSpacing: 2, color: W}}>{label}</div> : null}
      </div>
      <div style={{display: tag ? 'none' : 'block', marginTop: 10, textAlign: 'center', fontFamily: GROT, fontWeight: 800, fontSize: 40, letterSpacing: 2, color: W, textShadow: '0 3px 12px rgba(0,0,0,0.7)'}}>{label}</div>
    </div>
  );
};
export const BeforeAfter: React.FC<{t: number; stat?: boolean}> = ({t, stat}) => {
  if (t < BA.a || t > BA.b + 0.4) return null;
  const a = BA.a, p2 = BA.p2;
  const o = 1 - tween(t, BA.b, 0.35, EASE_IN);
  return (
    <AbsoluteFill>
      <Photo t={t} at={a} src="priya/b1_before.jpg" x={110} y={130} w={380} h={560} label="BEFORE" rot={0} tag={stat} />
      <Photo t={t} at={a + 0.35} src="priya/b1_after.jpg" x={590} y={130} w={380} h={560} label="AFTER" rot={0} tag={stat} />
      <div style={{opacity: o}}>{t >= a + 0.25 ? <Arrow x={470} y={50} t={t} at={a + 0.25} /> : null}</div>
      <Photo t={t} at={p2} src="priya/b2_before.jpg" x={110} y={830} w={380} h={560} label="BEFORE" rot={0} tag={stat} />
      <Photo t={t} at={p2 + 0.35} src="priya/b2_after.jpg" x={590} y={830} w={380} h={560} label="AFTER" rot={0} tag={stat} />
      <div style={{opacity: o}}>{t >= p2 + 0.25 ? <Arrow x={470} y={750} t={t} at={p2 + 0.25} /> : null}</div>
    </AbsoluteFill>
  );
};

/** Purple light flare sweep (reference transition), strong. */
const Flare: React.FC<{t: number; at: number}> = ({t, at}) => {
  const p = (t - at) / 0.95;
  if (p < 0 || p > 1) return null;
  const x = lerp(p, -40, 140);
  const o = Math.sin(p * Math.PI);
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity: o}}>
      <AbsoluteFill style={{background: `radial-gradient(80% 55% at ${x}% 42%, rgba(160,110,255,1) 0%, rgba(125,80,255,0.85) 30%, rgba(90,60,255,0.25) 60%, rgba(90,60,255,0) 85%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(50% 38% at ${x + 22}% 64%, rgba(255,120,220,1) 0%, rgba(255,120,210,0.5) 40%, rgba(255,120,210,0) 80%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(30% 22% at ${x - 10}% 30%, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0) 75%)`}} />
      <AbsoluteFill style={{background: 'rgba(170,140,255,0.35)', opacity: o}} />
    </AbsoluteFill>
  );
};

type Cap = {text: string; s: number; e: number};
export const CAPS = captions as Cap[];
export const Subs: React.FC<{t: number; marker?: boolean}> = ({t, marker}) => {
  let i = -1;
  CAPS.forEach((c, j) => {
    if (c.s - 0.03 <= t) i = j;
  });
  if (i < 0) return null;
  const c = CAPS[i];
  const n = CAPS[i + 1];
  if (t > c.e + 0.6 && (!n || t < n.s - 0.03)) return null;
  const k = tween(t, c.s - 0.03, 0.12);
  return (
    <div style={{position: 'absolute', left: 140, right: 140, top: 1560, display: 'flex', justifyContent: 'center', opacity: k}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 44, lineHeight: 1.2, textAlign: 'center', color: W, textShadow: '0 2px 6px rgba(0,0,0,0.75), 0 0 18px rgba(0,0,0,0.45)'}}>{marker && !(c.s >= TEST.a - 0.05 && c.s < TEST.b) ? <MarkedLine t={t} c={c} /> : c.text}</span>
    </div>
  );
};


// ------------------------------------------------------------------------------------------------
// Option variants (picked by the client): icon style, message wall layout, transformation numbers.
// ------------------------------------------------------------------------------------------------
export type PriyaOpts = {iconMode?: 'icons' | 'badge' | 'marker' | 'none'; wallMode?: 'old' | 'feed' | 'stack' | 'grid'; numMode?: 'none' | 'sticker' | 'stat' | 'counter'};
type Wd = {w: string; s: number; e: number};
export const WORDS = words as Wd[];
const wordAt = (w: string, near: number) => O(WORDS.reduce((best, x) => (x.w.replace(/[^\w]/g, '').toLowerCase() === w && Math.abs(x.s - near) < Math.abs(best - near) ? x.s : best), 1e9));
const N = {w72: wordAt('72', 56), w66: wordAt('66', 57.4), w34: wordAt('34', 58.7), w28: wordAt('28', 59.9)};

/** A: small frosted badge with a white line icon, top-left corner, well clear of her face. */
const Badge: React.FC<{t: number; ic: Icon; slot: number}> = ({t, ic, slot}) => {
  const a = O(ic.at), b = O(ic.end);
  if (t < a - 0.02 || t > b + 0.3) return null;
  const d = tween(t, a, 0.6, EASE_OUT);
  const k = popAt(t, a);
  const o = 1 - tween(t, b, 0.3, EASE_IN);
  return (
    <div style={{position: 'absolute', left: 64 + slot * 150, top: 150, width: 128, height: 128, borderRadius: '50%', background: 'rgba(255,255,255,0.16)', border: '1.5px solid rgba(255,255,255,0.45)',
      backdropFilter: 'blur(12px)', boxShadow: '0 10px 30px -10px rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: Math.min(1, k * 3) * o, scale: `${lerp(Math.min(1.04, k), 0.6, 1)}`}}>
      <svg width={74} height={74} viewBox="0 0 64 64">
        {PATHS[ic.k].map((pth, i) => (
          <path key={i} d={pth} fill="none" stroke={W} strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
        ))}
      </svg>
    </div>
  );
};

/** B: key words in the subtitles get a soft marker swipe as she says them. */
export const KEYS = ['kitchen', 'routine', 'flights', '6', 'inches', 'waist', '90', 'days', 'layovers', 'meal', '5', 'years', 'hotel', 'country', 'airport', 'gym', 'two', 'kilos', 'sugar', 'full', 'abs', 'mirror', '72', '66', '34', '28'];
const SKIP_MARK = (w: string, text: string) => (w === 'days' && !/90 days/.test(text)) || (w === 'inches' && !/6 inches/.test(text)) || (w === 'years' && !/5 years/.test(text)) || (w === 'two' && !/two kilos/i.test(text)) || (w === 'kilos' && !/two kilos/i.test(text));
export const MarkedLine: React.FC<{t: number; c: {text: string; s: number; e: number}}> = ({t, c}) => {
  const toks = c.text.split(' ');
  const ws = WORDS.filter((x) => O(x.s) >= c.s - 0.15 && O(x.s) <= c.e + 0.1);
  return (
    <>
      {toks.map((tok, i) => {
        const bare = tok.replace(/[^\w]/g, '').toLowerCase();
        const hit = KEYS.includes(bare) && !SKIP_MARK(bare, c.text);
        const wm = ws.find((x) => x.w.replace(/[^\w]/g, '').toLowerCase() === bare);
        const at = wm ? O(wm.s) : c.s + 0.1;
        const p = hit ? tween(t, at, 0.22, EASE_OUT) : 0;
        return (
          <React.Fragment key={i}>
            <span style={{padding: hit ? '0 6px' : 0, margin: hit ? '0 -6px' : 0, borderRadius: 6, backgroundImage: 'linear-gradient(rgba(139,108,255,0.9), rgba(139,108,255,0.9))', backgroundRepeat: 'no-repeat', backgroundSize: `${p * 100}% 100%`}}>{tok}</span>
            {i < toks.length - 1 ? ' ' : ''}
          </React.Fragment>
        );
      })}
    </>
  );
};

/** Message wall, option feed: one clean centred column, each message slides in at the bottom and the feed scrolls up. */
const FEED = [
  {src: 'priya/m1_hd.png', r: 1.086},
  {src: 'priya/m3_hd.png', r: 1.106},
  {src: 'priya/chat_abs_hd.png', r: 0.633},
  {src: 'priya/m5_hd.png', r: 1.09},
  {src: 'priya/m2_hd.png', r: 0.58},
];
const WallBg: React.FC<{t: number}> = ({t}) => {
  const bg = Math.min(tween(t, WALL.a, 0.3, EASE_OUT), 1 - tween(t, WALL.b, 0.3, EASE_IN));
  return <AbsoluteFill style={{background: 'rgba(10,10,14,0.66)', backdropFilter: 'blur(18px)', opacity: bg}} />;
};
export const WallFeed: React.FC<{t: number}> = ({t}) => {
  if (t < WALL.a - 0.05 || t > WALL.b + 0.3) return null;
  const w = 600, gap = 30, bottom = 1780;
  const step = (WALL.b - WALL.a - 0.4) / FEED.length;
  const hs = FEED.map((m) => w * m.r);
  // scroll: after message i arrives, the stack bottom sits at `bottom`
  let shift = 0;
  FEED.forEach((_, i) => {
    const at = WALL.a + 0.2 + i * step;
    shift += (hs[i] + gap) * tween(t, at, 0.45, EASE_OUT);
  });
  const o = 1 - tween(t, WALL.b, 0.3, EASE_IN);
  let y = bottom + gap;
  return (
    <AbsoluteFill>
      <WallBg t={t} />
      {FEED.map((m, i) => {
        const at = WALL.a + 0.2 + i * step;
        const top = y - shift;
        y += hs[i] + gap;
        if (t < at - 0.02) return null;
        const fade = clamp((top + hs[i] - 60) / 260);
        return (
          <div key={m.src} style={{position: 'absolute', left: (1080 - w) / 2, top, width: w, height: hs[i], borderRadius: 24, overflow: 'hidden', boxShadow: '0 20px 40px -16px rgba(0,0,0,0.7)', opacity: o * fade}}>
            <Img src={staticFile(m.src)} style={{width: '100%', height: '100%', display: 'block'}} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
/** Message wall, option stack: one message at a time, big and centred; earlier ones settle back behind it. */
const WallStack: React.FC<{t: number}> = ({t}) => {
  if (t < WALL.a - 0.05 || t > WALL.b + 0.3) return null;
  const w = 760;
  const step = (WALL.b - WALL.a - 0.4) / FEED.length;
  const o = 1 - tween(t, WALL.b, 0.3, EASE_IN);
  return (
    <AbsoluteFill>
      <WallBg t={t} />
      {FEED.map((m, i) => {
        const at = WALL.a + 0.2 + i * step;
        if (t < at - 0.02) return null;
        const k = tween(t, at, 0.5, EASE_OUT);
        // how far this card has been pushed back by later cards
        let back = 0;
        for (let j = i + 1; j < FEED.length; j++) back += tween(t, WALL.a + 0.2 + j * step, 0.5, EASE_OUT);
        if (back >= 1) return null;
        const h = w * m.r;
        return (
          <div key={m.src} style={{position: 'absolute', left: (1080 - w) / 2, top: 960 - h / 2, width: w, height: h, borderRadius: 26, overflow: 'hidden', boxShadow: '0 30px 60px -20px rgba(0,0,0,0.8)',
            translate: `0 ${lerp(k, 420, 0) - back * 260}px`, scale: `${1 - back * 0.06}`, opacity: o * Math.min(1, k * 2) * (1 - back)}}>
            <Img src={staticFile(m.src)} style={{width: '100%', height: '100%', display: 'block'}} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
/** Message wall, option grid: a tidy two-column board, equal widths and gutters, filling in one by one. */
const GRID = [
  {src: 'priya/m1_hd.png', r: 1.086, c: 0},
  {src: 'priya/m3_hd.png', r: 1.106, c: 1},
  {src: 'priya/chat_abs_hd.png', r: 0.633, c: 0},
  {src: 'priya/m5_hd.png', r: 1.09, c: 1},
  {src: 'priya/m2_hd.png', r: 0.58, c: 0},
  {src: 'priya/m4_hd.png', r: 1.721, c: 1},
];
const WallGrid: React.FC<{t: number}> = ({t}) => {
  if (t < WALL.a - 0.05 || t > WALL.b + 0.3) return null;
  const w = 450, gap = 28, x0 = (1080 - 2 * w - gap) / 2;
  const colH = [0, 0];
  GRID.forEach((m) => (colH[m.c] += w * m.r + gap));
  const tops = colH.map((h) => (1920 - (h - gap)) / 2);
  const step = (WALL.b - WALL.a - 0.6) / GRID.length;
  const o = 1 - tween(t, WALL.b, 0.3, EASE_IN);
  return (
    <AbsoluteFill>
      <WallBg t={t} />
      {GRID.map((m, i) => {
        const at = WALL.a + 0.2 + i * step;
        const h = w * m.r;
        const top = tops[m.c];
        tops[m.c] += h + gap;
        if (t < at - 0.02) return null;
        const k = tween(t, at, 0.45, EASE_OUT);
        return (
          <div key={m.src} style={{position: 'absolute', left: x0 + m.c * (w + gap), top, width: w, height: h, borderRadius: 20, overflow: 'hidden', boxShadow: '0 20px 40px -16px rgba(0,0,0,0.7)',
            opacity: o * k, translate: `0 ${lerp(k, 50, 0)}px`}}>
            <Img src={staticFile(m.src)} style={{width: '100%', height: '100%', display: 'block'}} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Transformation numbers on the before/after. Photo boxes: pair 1 y 130, pair 2 y 830; before x 110, after x 590; 380 x 560. */
const Pill: React.FC<{t: number; at: number; text: string; x: number; y: number}> = ({t, at, text, x, y}) => {
  if (t < at) return null;
  const k = popAt(t, at);
  return (
    <div style={{position: 'absolute', left: x, top: y, padding: '8px 20px', borderRadius: 999, background: W, boxShadow: '0 12px 26px -10px rgba(0,0,0,0.6)', fontFamily: GROT, fontWeight: 800, fontSize: 40, color: '#16141C', whiteSpace: 'nowrap',
      scale: `${lerp(Math.min(1.08, k), 0.3, 1)}`, opacity: Math.min(1, k * 3) * (1 - tween(t, BA.b, 0.35, EASE_IN)), translate: '-50% 0'}}>{text}</div>
  );
};
export const Numbers: React.FC<{t: number; mode: string}> = ({t, mode}) => {
  if (mode === 'none' || t < BA.a || t > BA.b + 0.4) return null;
  const o = 1 - tween(t, BA.b, 0.35, EASE_IN);
  if (mode === 'sticker') {
    return (
      <AbsoluteFill>
        <Pill t={t} at={N.w66} text="−6 kg" x={590 + 380 - 20} y={130 - 26} />
        <Pill t={t} at={N.w28} text="−6 in waist" x={590 + 380 - 60} y={830 - 26} />
      </AbsoluteFill>
    );
  }
  if (mode === 'stat') {
    // numbers replace the BEFORE / AFTER labels under the photos (those labels move inside the photos)
    const L: React.FC<{at: number; x: number; y: number; text: string; dim?: boolean}> = ({at, x, y, text, dim}) => {
      if (t < at) return null;
      const k = popAt(t, at);
      return (
        <div style={{position: 'absolute', left: x, top: y, width: 380, textAlign: 'center', fontFamily: ANTON, fontSize: 72, lineHeight: 1, color: dim ? 'rgba(255,255,255,0.75)' : W, textShadow: '0 4px 14px rgba(0,0,0,0.6)',
          opacity: Math.min(1, k * 3) * o, scale: `${lerp(Math.min(1.08, k), 0.5, 1)}`}}>{text}</div>
      );
    };
    return (
      <AbsoluteFill>
        <L at={N.w72} x={110} y={708} text="72 kg" dim />
        <L at={N.w66} x={590} y={708} text="66 kg" />
        <L at={N.w34} x={110} y={1408} text="34 in" dim />
        <L at={N.w28} x={590} y={1408} text="28 in" />
      </AbsoluteFill>
    );
  }
  // counter: the number on the AFTER photo ticks down as she says it
  const C: React.FC<{a: number; b: number; from: number; to: number; unit: string; y: number}> = ({a, b, from, to, unit, y}) => {
    if (t < a) return null;
    const v = Math.round(lerp(tween(t, a + 0.15, Math.max(0.4, b - a), EASE_OUT), from, to));
    const k = tween(t, a, 0.3, EASE_OUT);
    return (
      <div style={{position: 'absolute', left: 594, top: y + 560 - 200, width: 380, height: 200, borderRadius: '0 0 14px 14px', background: 'linear-gradient(rgba(0,0,0,0), rgba(0,0,0,0.75))', display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: 18, boxSizing: 'border-box', opacity: k * o}}>
        <span style={{fontFamily: ANTON, fontSize: 110, lineHeight: 1, color: W}}>{v}</span>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 40, color: W, marginLeft: 8, marginBottom: 12}}>{unit}</span>
      </div>
    );
  };
  return (
    <AbsoluteFill>
      <C a={Math.max(N.w72, BA.a + 0.65)} b={N.w66} from={72} to={66} unit="kg" y={130 + 4} />
      <C a={Math.max(N.w34, BA.p2 + 0.65)} b={N.w28} from={34} to={28} unit="in" y={830 + 4} />
    </AbsoluteFill>
  );
};

export const PriyaReel: React.FC<PriyaOpts & {layer?: 'all' | 'front' | 'subs' | 'flare' | 'behind' | 'subject'}> = ({iconMode = 'marker', wallMode = 'feed', numMode = 'stat', layer = 'all'}) => {
  const t = useCurrentFrame() / FPS;
  const subsOn = !(wallMode !== 'old' && t > WALL.a - 0.1 && t < WALL.b + 0.3);
  if (layer === 'behind' || layer === 'subject') return <AbsoluteFill><Her t={t} part={layer} /></AbsoluteFill>;
  if (layer === 'subs') return <AbsoluteFill>{subsOn ? <Subs t={t} marker={iconMode === 'marker'} /> : null}</AbsoluteFill>;
  if (layer === 'flare') return <AbsoluteFill>{FLARES.map((a, i) => <Flare key={i} t={t} at={a} />)}</AbsoluteFill>;
  const all = layer === 'all';
  return (
    <AbsoluteFill style={{backgroundColor: all ? '#000' : undefined}}>
      {all ? <Her t={t} /> : null}
      <Polaroid t={t} />
      {iconMode === 'icons' ? ICONS.map((ic, i) => <IconView key={i} t={t} ic={ic} />) : null}
      {iconMode === 'badge' ? ICONS.map((ic, i) => <Badge key={i} t={t} ic={ic} slot={ic.x === 190 ? 0 : ic.x === 710 ? 2 : ic.at > 35 && ic.at < 38 ? 1 : 0} />) : null}
      <Gym t={t} />
      {wallMode === 'old' ? <Wall t={t} /> : wallMode === 'feed' ? <WallFeed t={t} /> : wallMode === 'stack' ? <WallStack t={t} /> : <WallGrid t={t} />}
      {CHATS.map((s, i) => (
        <Chat key={i} t={t} s={s} />
      ))}
      <BeforeAfter t={t} stat={numMode === 'stat'} />
      <Numbers t={t} mode={numMode} />
      <Testimonial t={t} />
      {all && subsOn ? <Subs t={t} marker={iconMode === 'marker'} /> : null}
      {all ? FLARES.map((a, i) => <Flare key={i} t={t} at={a} />) : null}
    </AbsoluteFill>
  );
};
