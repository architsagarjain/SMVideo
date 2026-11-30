import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import {ANTON} from '../series/kit2';
import {GROT} from '../ads/extras';
import phrases from './phrases.json';
import timemap from './timemap.json';

/**
 * EPG reel (9:16, ~80 s, no music). Style = two references combined:
 *  - ref 2: word-by-word kinetic captions, small lead words + one big lime keyword with a glow, jump-cut framing, whip blur;
 *  - ref 1: full-screen dark ribbed "cards" with chrome condensed type and small glass UI chips, a big chrome word
 *    behind her head, glitch / RGB transitions.
 */
export const EPG_FRAMES = (timemap as {frames: number}).frames;
const FPS = 30;
const W = '#FFFFFF';
const LIME = '#D9FF45';
const clamp = (x: number) => Math.max(0, Math.min(1, x));
type Wd = {t: string; s: number; e: number; k: boolean};
type Ph = {words: Wd[]; pos: string};
const PH = phrases as Ph[];
const pStart = (p: Ph) => p.words[0].s;

// ------------------------------------------------------------------------------------------------
// Timeline
// ------------------------------------------------------------------------------------------------
const CARDS = {c1: [9.75, 13.3], c2: [20.8, 24.55], c3: [25.6, 27.85], c4: [36.9, 40.75], c5: [48.45, 56.05]} as const;
const BROLL = [
  {src: 'pipe', start: 15.9, end: 17.62, from: 0.6},
  {src: 'bar', start: 57.6, end: 58.9, from: 0.4},
  {src: 'pipe', start: 58.9, end: 60.5, from: 2.0},
];
const BEHIND = {start: 8.5, end: 9.75, at: 8.57, subjectFrom: 7.2};
const WHIPS = [17.7, 31.51, 46.58, 62.98, 75.01];
const CHIPS = [
  {at: 2.44, end: 4.6, x: 700, y: 1160, icon: '◎', text: 'Lab-developed fat', tone: 'good'},
  {at: 44.6, end: 46.5, x: 640, y: 1190, icon: '↓', text: 'Not absorbed', tone: 'good'},
  {at: 68.72, end: 71.8, x: 40, y: 1170, icon: '!', text: 'Still check the label', tone: 'warn'},
  {at: 79.29, end: 80.5, x: 640, y: 1170, icon: '✉', text: 'Sent to your DMs', tone: 'good'},
] as const;
const inCard = (t: number) => Object.values(CARDS).some(([a, b]) => t >= a && t < b);
const inBroll = (t: number) => BROLL.some((b) => t >= b.start && t < b.end);

// jump-cut framing: alternate framing on each new spoken phrase (hard cuts, like ref 2)
const SCALES = [1.0, 1.12];
const framingAt = (t: number) => {
  let idx = 0;
  PH.forEach((p, i) => {
    if (pStart(p) <= t) idx = i;
  });
  return SCALES[idx % 2];
};

// ------------------------------------------------------------------------------------------------
// Her footage (+ whip blur on sentence changes)
// ------------------------------------------------------------------------------------------------
const Her: React.FC<{t: number}> = ({t}) => {
  const s = framingAt(t);
  const w = WHIPS.find((x) => Math.abs(t - x) < 0.14);
  const d = w ? (t - w) / 0.14 : 0; // -1..1
  const blur = w ? (1 - Math.abs(d)) * 26 : 0;
  return (
    <AbsoluteFill style={{scale: `${s}`, transformOrigin: '540px 1050px', translate: `${w ? d * -90 : 0}px 0`, filter: blur ? `blur(${blur}px)` : undefined}}>
      <OffthreadVideo src={staticFile('epg/footage_1080.mp4')} muted style={{width: 1080, height: 1920}} />
    </AbsoluteFill>
  );
};

/** Big chrome "EPG" behind her head (ref 1). */
const chrome: React.CSSProperties = {background: 'linear-gradient(180deg, #FFFFFF 0%, #E3E6EA 38%, #9AA1AA 52%, #F2F4F6 78%, #B9BEC5 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', display: 'inline-block'};
const BehindWord: React.FC<{t: number}> = ({t}) => {
  if (t < BEHIND.start - 0.05 || t > BEHIND.end + 0.05) return null;
  const s = framingAt(t);
  return (
    <AbsoluteFill style={{scale: `${s}`, transformOrigin: '540px 1050px'}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 430, display: 'flex', justifyContent: 'center', gap: 10}}>
        {'EPG'.split('').map((ch, i) => {
          const p = tween(t, BEHIND.at + i * 0.06, 0.35, EASE_OUT);
          return (
            <span key={i} style={{...chrome, fontFamily: ANTON, fontSize: 520, lineHeight: 1, opacity: p, translate: `0 ${lerp(p, 120, 0)}px`, filter: `drop-shadow(0 18px 30px rgba(0,0,0,0.35)) blur(${(1 - p) * 10}px)`}}>
              {ch}
            </span>
          );
        })}
      </div>
      <Sequence from={Math.round(BEHIND.subjectFrom * FPS)} layout="none">
        <AbsoluteFill>
          <OffthreadVideo src={staticFile('epg/subject_epg.webm')} transparent muted style={{width: 1080, height: 1920}} />
        </AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// Kinetic captions (ref 2): small lead words, one big lime keyword, small tail words
// ------------------------------------------------------------------------------------------------
const word = (t: number, s: number) => {
  const p = tween(t, s - 0.05, 0.22, EASE_OUT);
  return {opacity: p, filter: `blur(${(1 - p) * 8}px)`, translate: `0 ${lerp(p, 10, 0)}px`, display: 'inline-block'} as React.CSSProperties;
};
const shadow = '0 2px 8px rgba(0,0,0,0.55), 0 0 22px rgba(0,0,0,0.35)';
const Captions: React.FC<{t: number}> = ({t}) => {
  let pi = -1;
  PH.forEach((p, i) => {
    if (pStart(p) - 0.05 <= t) pi = i;
  });
  if (pi < 0) return null;
  const p = PH[pi];
  if (p.pos === 'card' || inCard(t)) return null;
  const next = PH[pi + 1];
  const end = next ? pStart(next) - 0.05 : 99;
  const out = tween(t, end - 0.1, 0.1, EASE_IN);
  if (p.pos === 'behind') {
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 1420, display: 'flex', justifyContent: 'center', gap: 14, opacity: 1 - out}}>
        {p.words.map((w, i) => (
          <span key={i} style={{fontFamily: GROT, fontWeight: 600, fontSize: 50, color: W, textShadow: shadow, ...word(t, w.s)}}>{w.t}</span>
        ))}
      </div>
    );
  }
  const k0 = p.words.findIndex((w) => w.k);
  const k1 = k0 < 0 ? -1 : p.words.length - 1 - [...p.words].reverse().findIndex((w) => w.k);
  const pre = k0 < 0 ? p.words : p.words.slice(0, k0);
  const key = k0 < 0 ? [] : p.words.slice(k0, k1 + 1);
  const post = k0 < 0 ? [] : p.words.slice(k1 + 1);
  const keyText = key.map((w) => w.t).join(' ');
  const keySize = Math.min(168, Math.floor(1900 / Math.max(5, keyText.length)));
  const kp = key.length ? tween(t, key[0].s - 0.06, 0.3, EASE_OUT) : 0;
  const low = p.pos === 'low';
  const onBroll = inBroll(t);
  const small = (ws: Wd[]) => (
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 14px', maxWidth: 960}}>
      {ws.map((w, i) => (
        <span key={i} style={{fontFamily: GROT, fontWeight: 600, fontSize: 48, color: W, textShadow: shadow, ...word(t, w.s)}}>{w.t}</span>
      ))}
    </div>
  );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: low ? 1330 : onBroll ? 760 : 330, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2, opacity: 1 - out, filter: out ? `blur(${out * 10}px)` : undefined}}>
      {pre.length ? small(pre) : null}
      {key.length ? (
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: keySize, lineHeight: 1.02, letterSpacing: -keySize * 0.035, color: LIME, textShadow: `0 0 34px rgba(217,255,69,0.55), 0 4px 18px rgba(0,0,0,0.45)`,
          opacity: kp, scale: `${lerp(kp, 1.18, 1)}`, filter: `blur(${(1 - kp) * 18}px)`, whiteSpace: 'nowrap'}}>{keyText}</span>
      ) : null}
      {post.length ? small(post) : null}
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// Glass UI chips (ref 1)
// ------------------------------------------------------------------------------------------------
const TONE = {good: LIME, bad: '#FF5A5A', warn: '#FFC23D'} as const;
const Chips: React.FC<{t: number}> = ({t}) => (
  <>
    {CHIPS.map((c) => {
      if (t < c.at - 0.02 || t > c.end + 0.25 || inCard(t)) return null;
      const p = tween(t, c.at, 0.35, EASE_OUT);
      const o = 1 - tween(t, c.end, 0.25, EASE_IN);
      return (
        <div key={c.text} style={{position: 'absolute', left: c.x, top: c.y, display: 'flex', alignItems: 'center', gap: 14, padding: '14px 22px 14px 14px', borderRadius: 18,
          background: 'linear-gradient(180deg, rgba(40,42,46,0.92), rgba(18,19,22,0.92))', border: '1px solid rgba(255,255,255,0.14)', boxShadow: '0 14px 30px -10px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.12)',
          opacity: p * o, translate: `0 ${lerp(p, 26, 0)}px`, scale: `${lerp(p, 0.9, 1)}`, rotate: '-3deg'}}>
          <span style={{width: 42, height: 42, borderRadius: 12, background: 'rgba(255,255,255,0.08)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: GROT, fontWeight: 800, fontSize: 26, color: TONE[c.tone]}}>{c.icon}</span>
          <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 32, color: W, whiteSpace: 'nowrap'}}>{c.text}</span>
        </div>
      );
    })}
  </>
);

// ------------------------------------------------------------------------------------------------
// Full-screen dark cards (ref 1)
// ------------------------------------------------------------------------------------------------
const CardBg: React.FC<{t: number; a: number}> = ({t, a}) => (
  <AbsoluteFill style={{background: 'repeating-linear-gradient(90deg, #121416 0px, #23262a 16px, #121416 32px)'}}>
    <AbsoluteFill style={{background: 'linear-gradient(118deg, rgba(255,255,255,0) 46%, rgba(255,255,255,0.10) 46.2%, rgba(255,255,255,0.04) 70%, rgba(255,255,255,0.0) 100%)', translate: `${lerp(clamp((t - a) / 4), -60, 60)}px 0`}} />
    <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.55) 100%)'}} />
  </AbsoluteFill>
);
const Head: React.FC<{t: number; at: number; small: string; big: string; top?: number; size?: number}> = ({t, at, small, big, top = 300, size = 150}) => {
  const a = tween(t, at, 0.3, EASE_OUT);
  const b = tween(t, at + 0.12, 0.4, EASE_OUT);
  return (
    <div style={{position: 'absolute', left: 40, right: 40, top, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 34, letterSpacing: 3, color: 'rgba(255,255,255,0.85)', opacity: a}}>{small}</span>
      <span style={{...chrome, fontFamily: ANTON, fontSize: size, lineHeight: 0.95, textAlign: 'center', opacity: b, translate: `0 ${lerp(b, 24, 0)}px`, filter: `blur(${(1 - b) * 8}px)`,
        textShadow: 'none'}}>{big}</span>
    </div>
  );
};
const Tag: React.FC<{t: number; at: number; x: number; y: number; text: string; color?: string}> = ({t, at, x, y, text, color = LIME}) => {
  const p = tween(t, at, 0.35, EASE_OUT);
  return (
    <div style={{position: 'absolute', left: x, top: y, display: 'flex', alignItems: 'center', gap: 10, padding: '10px 18px', borderRadius: 14, background: 'rgba(28,30,34,0.95)', border: '1px solid rgba(255,255,255,0.14)',
      opacity: p, translate: `0 ${lerp(p, 16, 0)}px`, boxShadow: '0 12px 26px -10px rgba(0,0,0,0.7)'}}>
      <span style={{width: 12, height: 12, borderRadius: 6, background: color, boxShadow: `0 0 12px ${color}`}} />
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 30, color: W, whiteSpace: 'nowrap'}}>{text}</span>
    </div>
  );
};

/** Triglyceride: glycerol backbone + three fatty-acid chains. mode: build | cut | shield */
const Molecule: React.FC<{t: number; at: number; mode: 'build' | 'cut' | 'shield'; cutAt?: number}> = ({t, at, mode, cutAt = 0}) => {
  const X0 = 330, Ys = [820, 980, 1140], SEG = 64, N = 7;
  const draw = mode === 'build' ? tween(t, at + 0.2, 1.4, EASE_OUT) : 1;
  const cut = mode === 'cut' ? tween(t, cutAt, 0.9, EASE_OUT) : 0;
  const zig = (y: number) => {
    let d = `M ${X0 + 40} ${y}`;
    for (let i = 1; i <= N; i++) d += ` L ${X0 + 40 + i * SEG} ${y + (i % 2 ? -34 : 0)}`;
    return d;
  };
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
      <defs>
        <filter id="gl"><feGaussianBlur stdDeviation="6" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
      </defs>
      <rect x={X0 - 26} y={Ys[0] - 60} width={52} height={Ys[2] - Ys[0] + 120} rx={26} fill="rgba(255,255,255,0.92)" />
      {Ys.map((y, i) => {
        const dx = cut * (240 + i * 60), dy = cut * (i - 1) * 90;
        const enz = mode !== 'build' ? tween(t, (mode === 'cut' ? cutAt : at + 0.6) - 0.5 + i * 0.12, 0.45, EASE_OUT) : 0;
        const bounce = mode === 'shield' ? Math.max(0, Math.sin(clamp((t - at - 0.9 - i * 0.12) / 0.6) * Math.PI)) : 0;
        const ex = X0 + 60 + lerp(enz, -500, 0) - bounce * 0;
        const eAway = mode === 'shield' ? tween(t, at + 1.3 + i * 0.12, 0.6, EASE_OUT) : mode === 'cut' ? tween(t, cutAt + 0.3, 0.5, EASE_OUT) : 0;
        return (
          <g key={i}>
            <circle cx={X0} cy={y} r={22} fill="#0F1113" stroke={W} strokeWidth={6} />
            <g style={{translate: `${dx}px ${dy}px`, opacity: 1 - cut * 0.55}}>
              <path d={zig(y)} fill="none" stroke={LIME} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} filter="url(#gl)" />
              {Array.from({length: N}).map((_, j) => (
                <circle key={j} cx={X0 + 40 + (j + 1) * SEG} cy={y + ((j + 1) % 2 ? -34 : 0)} r={9} fill={LIME} opacity={draw > (j + 1) / N ? 1 : 0} />
              ))}
            </g>
            {mode === 'shield' ? (
              <circle cx={X0 + 34} cy={y} r={46} fill="none" stroke={LIME} strokeWidth={5} opacity={tween(t, at + 0.4 + i * 0.1, 0.4)} filter="url(#gl)" strokeDasharray="10 8" />
            ) : null}
            {mode !== 'build' && enz > 0 ? (
              <g style={{translate: `${ex - X0 - 60 - eAway * 260}px 0`, opacity: mode === 'cut' ? 1 - eAway : 1 - eAway * 0.8}}>
                <circle cx={X0 - 70} cy={y} r={30} fill="#3BC7FF" opacity={0.9} />
                <path d={`M ${X0 - 80} ${y - 10} L ${X0 - 60} ${y} L ${X0 - 80} ${y + 10}`} stroke="#0F1113" strokeWidth={5} fill="none" />
                {mode === 'shield' && eAway > 0.2 ? <text x={X0 - 70} y={y - 44} fill="#FF5A5A" fontFamily={GROT} fontWeight={800} fontSize={34} textAnchor="middle">✕</text> : null}
              </g>
            ) : null}
          </g>
        );
      })}
    </svg>
  );
};

const Gauge: React.FC<{t: number; at: number}> = ({t, at}) => {
  const p = tween(t, at + 0.2, 1.4, EASE_OUT);
  const R = 300, cx = 540, cy = 1240;
  const ang = lerp(p, 0, 0.92) * Math.PI;
  const arc = (a0: number, a1: number) => `M ${cx - R * Math.cos(a0)} ${cy - R * Math.sin(a0)} A ${R} ${R} 0 0 1 ${cx - R * Math.cos(a1)} ${cy - R * Math.sin(a1)}`;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
      <path d={arc(0, Math.PI)} stroke="rgba(255,255,255,0.12)" strokeWidth={26} fill="none" strokeLinecap="round" />
      {ang > 0.01 ? <path d={arc(0, ang)} stroke={LIME} strokeWidth={26} fill="none" strokeLinecap="round" style={{filter: `drop-shadow(0 0 14px ${LIME})`}} /> : null}
      {Array.from({length: 11}).map((_, i) => {
        const a = (i / 10) * Math.PI;
        return <line key={i} x1={cx - (R + 34) * Math.cos(a)} y1={cy - (R + 34) * Math.sin(a)} x2={cx - (R + 54) * Math.cos(a)} y2={cy - (R + 54) * Math.sin(a)} stroke="rgba(255,255,255,0.4)" strokeWidth={4} />;
      })}
    </svg>
  );
};

const Card: React.FC<{t: number; a: number; b: number; children: React.ReactNode}> = ({t, a, b, children}) => {
  if (t < a || t >= b) return null;
  const inG = 1 - clamp((t - a) / 0.18); // glitch in
  const outG = clamp((t - (b - 0.16)) / 0.16); // glitch out
  const g = Math.max(inG, outG);
  return (
    <AbsoluteFill style={{filter: g ? `blur(${g * 6}px)` : undefined}}>
      <CardBg t={t} a={a} />
      {children}
      {g ? (
        <>
          <AbsoluteFill style={{background: 'rgba(255,40,80,0.18)', mixBlendMode: 'screen', translate: `${g * 22}px 0`}} />
          <AbsoluteFill style={{background: 'rgba(40,200,255,0.18)', mixBlendMode: 'screen', translate: `${-g * 22}px 0`}} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};

const Cards: React.FC<{t: number}> = ({t}) => {
  const [a1, b1] = CARDS.c1, [a2, b2] = CARDS.c2, [a3, b3] = CARDS.c3, [a4, b4] = CARDS.c4, [a5, b5] = CARDS.c5;
  const n92 = Math.round(lerp(tween(t, 9.85, 1.0, EASE_OUT), 0, 92));
  const r1 = tween(t, 50.48, 0.8, EASE_OUT), r2 = tween(t, 54.44, 0.8, EASE_OUT);
  const bar = (x: number, y: number, label: string, val: string, p: number, frac: number, c: string, at: number) => (
    <div style={{position: 'absolute', left: x, right: 80, top: y, opacity: tween(t, at, 0.3), translate: `0 ${lerp(tween(t, at, 0.4, EASE_OUT), 20, 0)}px`}}>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 40, color: 'rgba(255,255,255,0.85)'}}>{label}</span>
        <span style={{...chrome, fontFamily: ANTON, fontSize: 150, lineHeight: 1}}>{val}</span>
      </div>
      <div style={{marginTop: 14, height: 26, borderRadius: 13, background: 'rgba(255,255,255,0.1)', overflow: 'hidden'}}>
        <div style={{width: `${frac * p * 100}%`, height: '100%', borderRadius: 13, background: c, boxShadow: `0 0 18px ${c}`}} />
      </div>
    </div>
  );
  return (
    <>
      <Card t={t} a={a1} b={b1}>
        <Head t={t} at={a1} small="AND IT HAS" big={`${n92}%`} size={300} top={330} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 720, display: 'flex', justifyContent: 'center'}}>
          <span style={{...chrome, fontFamily: ANTON, fontSize: 120, lineHeight: 1, opacity: tween(t, 10.99, 0.3)}}>FEWER CALORIES</span>
        </div>
        <Gauge t={t} at={a1} />
        <Tag t={t} at={11.85} x={330} y={1330} text="than regular fat" color="#FF5A5A" />
      </Card>
      <Card t={t} a={a2} b={b2}>
        <Head t={t} at={a2} small="MADE UP OF A" big="GLYCEROL BACKBONE" size={128} top={300} />
        <Molecule t={t} at={a2} mode="build" />
        <Tag t={t} at={21.72} x={110} y={1260} text="Glycerol backbone" color={W} />
        <Tag t={t} at={23.62} x={560} y={1260} text="Fatty acids" />
      </Card>
      <Card t={t} a={a3} b={b3}>
        <Head t={t} at={a3} small="YOUR DIGESTIVE ENZYMES" big="BREAK THEM DOWN" size={132} top={300} />
        <Molecule t={t} at={a3} mode="cut" cutAt={26.58} />
        <Tag t={t} at={26.08} x={110} y={1300} text="Enzymes" color="#3BC7FF" />
      </Card>
      <Card t={t} a={a4} b={b4}>
        <Head t={t} at={a4} small="MAKING IT MUCH" big="HARDER" size={240} top={290} />
        <Molecule t={t} at={a4} mode="shield" />
        <Tag t={t} at={38.61} x={110} y={1300} text="Enzymes can't break it down" color="#FF5A5A" />
      </Card>
      <Card t={t} a={a5} b={b5}>
        <Head t={t} at={a5} small="1 GRAM OF" big="FAT" size={200} top={300} />
        {bar(80, 760, 'Regular fat', `${Math.round(lerp(r1, 0, 9))} kcal`, r1, 1, '#FF5A5A', 49.06)}
        {bar(80, 1060, 'EPG', `${lerp(r2, 0, 0.7).toFixed(1)} kcal`, r2, 0.7 / 9, LIME, 52.58)}
        <Tag t={t} at={53.9} x={320} y={1380} text="only 0.7 calories" />
      </Card>
    </>
  );
};

// ------------------------------------------------------------------------------------------------
// B-roll (whip in / out)
// ------------------------------------------------------------------------------------------------
const Broll: React.FC<{t: number}> = ({t}) => (
  <>
    {BROLL.map((b, i) => {
      if (t < b.start || t >= b.end) return null;
      const p = tween(t, b.start, 0.2, EASE_OUT);
      const chain = BROLL.some((o) => Math.abs(o.end - b.start) < 0.05);
      return (
        <AbsoluteFill key={i} style={{translate: `${chain ? 0 : lerp(p, 140, 0)}px 0`, filter: chain || p >= 1 ? undefined : `blur(${(1 - p) * 22}px)`}}>
          <Sequence from={Math.round(b.start * FPS)} layout="none">
            <OffthreadVideo src={staticFile(`epg/broll/${b.src}.mp4`)} startFrom={Math.round(b.from * FPS)} muted style={{width: 1080, height: 1920, objectFit: 'cover', scale: `${lerp(clamp((t - b.start) / 2), 1.04, 1.1)}`}} />
          </Sequence>
          <AbsoluteFill style={{background: 'rgba(0,0,0,0.25)'}} />
        </AbsoluteFill>
      );
    })}
  </>
);

/** Soft shading at the top / bottom so white + lime type reads on her bright wall. */
const Shade: React.FC = () => <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 36%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.38) 100%)'}} />;

export const EpgReel: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Her t={t} />
      <BehindWord t={t} />
      <Shade />
      <Broll t={t} />
      <Chips t={t} />
      <Captions t={t} />
      <Cards t={t} />
    </AbsoluteFill>
  );
};
