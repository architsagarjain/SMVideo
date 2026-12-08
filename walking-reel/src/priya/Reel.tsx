import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import {popAt} from '../series/kit2';
import {GROT} from '../ads/extras';
import captions from './captions.json';
import timemap from './timemap.json';

/**
 * Priya case study (9:16, ~85 s, no music). Style after the reference: minimal small subtitles, small white line
 * icons drawing in beside the speaker, a purple light-flare transition, before/after pairs popping in around her
 * with curved arrows, plus her proof: WhatsApp messages, gym clip, and her own words from the call.
 */
export const PRIYA_FRAMES = (timemap as {frames: number}).frames;
const FPS = 30;
const W = '#FFFFFF';
const S0 = 53.62;
const G = 11.2;
const O = (t: number) => (t < S0 ? t : t + G); // source -> output seconds
const clamp = (x: number) => Math.max(0, Math.min(1, x));
const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.25) => (t < a || t > b + fo ? 0 : Math.min(tween(t, a, fi, EASE_OUT), 1 - tween(t, b, fo, EASE_IN)));

// ------------------------------------------------------------------------------------------------
// Timeline (source seconds unless noted)
// ------------------------------------------------------------------------------------------------
const FLARES = [O(27.15), S0 - 0.15, S0 + G - 0.2, O(68.25)]; // output seconds
const TEST = {a: S0, b: S0 + G}; // testimonial window (output)
const BA = {a: O(56.0), b: O(61.0), p2: O(58.27)};
type Icon = {at: number; end: number; k: string; x: number; y: number};
const ICONS: Icon[] = [
  {at: 2.2, end: 3.0, k: 'pot', x: 120, y: 760},
  {at: 3.07, end: 4.35, k: 'clock', x: 820, y: 760},
  {at: 4.43, end: 6.6, k: 'plane', x: 120, y: 760},
  {at: 7.29, end: 10.9, k: 'tape', x: 820, y: 760},
  {at: 11.74, end: 12.7, k: 'plane', x: 120, y: 760},
  {at: 14.04, end: 15.9, k: 'pin', x: 820, y: 760},
  {at: 17.77, end: 18.7, k: 'plate', x: 120, y: 760},
  {at: 21.43, end: 26.8, k: 'calendar', x: 820, y: 760},
  {at: 35.77, end: 37.85, k: 'hotel', x: 120, y: 760},
  {at: 36.33, end: 37.85, k: 'globe', x: 470, y: 470},
  {at: 37.09, end: 37.85, k: 'plane', x: 820, y: 760},
  {at: 49.51, end: 53.3, k: 'sugar', x: 820, y: 760},
  {at: 70.54, end: 74.2, k: 'chat', x: 820, y: 760},
];
type Shot = {at: number; end: number; src: string; w: number; y: number; rot: number};
const CHATS: Shot[] = [
  {at: 41.77, end: 44.35, src: 'priya/chat_2kg.png', w: 760, y: 300, rot: -2},
  {at: 53.84, end: 55.95, src: 'priya/chat_6kg.png', w: 560, y: 180, rot: 2},
  {at: 64.51, end: 68.2, src: 'priya/chat_abs.png', w: 720, y: 300, rot: -2},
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
const Her: React.FC<{t: number}> = ({t}) => {
  const src = t < S0 ? t : t >= S0 + G ? t - G : S0;
  const ba = Math.max(win(t, BA.a, BA.b, 0.35, 0.35));
  return (
    <AbsoluteFill style={{scale: `${zoomAt(src)}`, transformOrigin: '540px 1000px', filter: ba ? `blur(${ba * 10}px) brightness(${1 - ba * 0.35})` : undefined}}>
      <Sequence durationInFrames={Math.round(S0 * FPS)} layout="none">
        <OffthreadVideo src={staticFile('priya/footage_1080.mp4')} muted style={{width: 1080, height: 1920}} />
      </Sequence>
      <Sequence from={Math.round((S0 + G) * FPS)} layout="none">
        <OffthreadVideo src={staticFile('priya/footage_1080.mp4')} startFrom={Math.round(S0 * FPS)} muted style={{width: 1080, height: 1920}} />
      </Sequence>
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
    <svg width={180} height={180} viewBox="0 0 64 64" style={{position: 'absolute', left: ic.x - 20, top: ic.y - 20, opacity: o, scale: `${lerp(Math.min(1, d * 1.6), 0.8, 1)}`, filter: 'drop-shadow(0 0 10px rgba(255,255,255,0.9))'}}>
      {PATHS[ic.k].map((p, i) => (
        <path key={i} d={p} fill="none" stroke="#1E1B26" strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      ))}
    </svg>
  );
};

// ------------------------------------------------------------------------------------------------
// Photo / clip cards
// ------------------------------------------------------------------------------------------------
const Polaroid: React.FC<{t: number}> = ({t}) => {
  const a = O(1.04), b = O(6.6);
  if (t < a || t > b + 0.3) return null;
  const k = popAt(t, a);
  const o = 1 - tween(t, b, 0.3, EASE_IN);
  return (
    <div style={{position: 'absolute', left: 680, top: 300, width: 300, padding: '14px 14px 46px', background: W, borderRadius: 6, boxShadow: '0 22px 44px -16px rgba(0,0,0,0.55)', rotate: '6deg',
      scale: `${lerp(Math.min(1.06, k), 0.5, 1)}`, opacity: Math.min(1, k * 3) * o}}>
      <Img src={staticFile('priya/qatar.jpg')} style={{width: '100%', height: 340, objectFit: 'cover', objectPosition: '50% 30%', borderRadius: 2}} />
    </div>
  );
};

const Chat: React.FC<{t: number; s: Shot}> = ({t, s}) => {
  const a = O(s.at), b = O(s.end);
  if (t < a || t > b + 0.3) return null;
  const k = popAt(t, a);
  const o = 1 - tween(t, b, 0.3, EASE_IN);
  return (
    <div style={{position: 'absolute', left: (1080 - s.w) / 2, top: s.y, width: s.w, borderRadius: 26, overflow: 'hidden', boxShadow: '0 26px 50px -18px rgba(0,0,0,0.7)', rotate: `${s.rot}deg`,
      scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3) * o, translate: `0 ${lerp(Math.min(1, k), 40, 0)}px`}}>
      <Img src={staticFile(s.src)} style={{width: '100%', display: 'block'}} />
    </div>
  );
};

const Gym: React.FC<{t: number}> = ({t}) => {
  const a = O(37.91), b = O(41.6);
  if (t < a || t > b + 0.3) return null;
  const k = popAt(t, a);
  const o = 1 - tween(t, b, 0.3, EASE_IN);
  return (
    <div style={{position: 'absolute', left: 340, top: 120, width: 400, height: 546, borderRadius: 24, overflow: 'hidden', border: `6px solid ${W}`, boxShadow: '0 24px 50px -16px rgba(0,0,0,0.6)', rotate: '-3deg',
      scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3) * o}}>
      <Sequence from={Math.round(a * FPS)} layout="none">
        <OffthreadVideo src={staticFile('priya/gym.mp4')} startFrom={30} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </Sequence>
    </div>
  );
};

/** Her own words from the call: the iPad recording on a soft, dark backdrop. */
const Testimonial: React.FC<{t: number}> = ({t}) => {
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
const Photo: React.FC<{t: number; at: number; src: string; x: number; y: number; w: number; h: number; label: string; rot: number}> = ({t, at, src, x, y, w, h, label, rot}) => {
  const k = popAt(t, at);
  const o = 1 - tween(t, BA.b, 0.35, EASE_IN);
  if (t < at) return null;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, rotate: `${rot}deg`, scale: `${lerp(Math.min(1.05, k), 0.5, 1)}`, opacity: Math.min(1, k * 3) * o, translate: `0 ${lerp(Math.min(1, k), 60, 0)}px`}}>
      <div style={{width: w, height: h, borderRadius: 8, overflow: 'hidden', border: `5px solid ${W}`, boxShadow: '0 22px 44px -14px rgba(0,0,0,0.7)'}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </div>
      <div style={{marginTop: 10, textAlign: 'center', fontFamily: GROT, fontWeight: 800, fontSize: 40, letterSpacing: 2, color: W, textShadow: '0 3px 12px rgba(0,0,0,0.7)'}}>{label}</div>
    </div>
  );
};
const BeforeAfter: React.FC<{t: number}> = ({t}) => {
  if (t < BA.a || t > BA.b + 0.4) return null;
  const a = BA.a, p2 = BA.p2;
  const o = 1 - tween(t, BA.b, 0.35, EASE_IN);
  return (
    <AbsoluteFill>
      <Photo t={t} at={a} src="priya/b1_before.jpg" x={90} y={190} w={270} h={540} label="BEFORE" rot={-3} />
      <Photo t={t} at={a + 0.35} src="priya/b1_after.jpg" x={420} y={160} w={270} h={540} label="AFTER" rot={2} />
      <div style={{opacity: o}}>{t >= a + 0.25 ? <Arrow x={290} y={95} t={t} at={a + 0.25} /> : null}</div>
      <Photo t={t} at={p2} src="priya/b2_before.jpg" x={380} y={860} w={250} h={520} label="BEFORE" rot={-2} />
      <Photo t={t} at={p2 + 0.35} src="priya/b2_after.jpg" x={710} y={830} w={250} h={520} label="AFTER" rot={3} />
      <div style={{opacity: o}}>{t >= p2 + 0.25 ? <Arrow x={570} y={770} t={t} at={p2 + 0.25} /> : null}</div>
    </AbsoluteFill>
  );
};

/** Purple light flare sweep (reference transition). */
const Flare: React.FC<{t: number; at: number}> = ({t, at}) => {
  const p = (t - at) / 0.75;
  if (p < 0 || p > 1) return null;
  const x = lerp(p, -30, 130);
  const o = Math.sin(p * Math.PI);
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity: o}}>
      <AbsoluteFill style={{background: `radial-gradient(55% 40% at ${x}% 40%, rgba(150,110,255,0.95) 0%, rgba(120,80,255,0.55) 35%, rgba(90,60,255,0) 75%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(35% 28% at ${x + 18}% 62%, rgba(255,130,220,0.9) 0%, rgba(255,120,210,0) 70%)`}} />
      <AbsoluteFill style={{background: 'rgba(255,255,255,0.18)', opacity: o}} />
    </AbsoluteFill>
  );
};

type Cap = {text: string; s: number; e: number};
const CAPS = captions as Cap[];
const Subs: React.FC<{t: number}> = ({t}) => {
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
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 44, lineHeight: 1.2, textAlign: 'center', color: W, textShadow: '0 2px 6px rgba(0,0,0,0.75), 0 0 18px rgba(0,0,0,0.45)'}}>{c.text}</span>
    </div>
  );
};

export const PriyaReel: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Her t={t} />
      <Polaroid t={t} />
      {ICONS.map((ic, i) => (
        <IconView key={i} t={t} ic={ic} />
      ))}
      <Gym t={t} />
      {CHATS.map((s, i) => (
        <Chat key={i} t={t} s={s} />
      ))}
      <BeforeAfter t={t} />
      <Testimonial t={t} />
      <Subs t={t} />
      {FLARES.map((a, i) => (
        <Flare key={i} t={t} at={a} />
      ))}
    </AbsoluteFill>
  );
};
