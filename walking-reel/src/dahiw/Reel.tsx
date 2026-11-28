import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import {ANTON, chunkAt, popAt} from '../series/kit2';
import {GROT} from '../ads/extras';
import captions from './captions.json';
import timemap from './timemap.json';

/**
 * Dahi video, 16:9 (1920x1080), ~34 s, no music. Her full landscape frame (she stands right of centre);
 * the dahi B-roll plays inside one calm card on the left (over the posters) instead of cutting full screen,
 * so the edit doesn't keep jumping between shots. Only the cold open is full-screen B-roll.
 * Black text on the light wall / white card; hand-drawn marker scores; real kitchen sound from the clips.
 */
export const DAHIW_FRAMES = (timemap as {frames: number}).frames;
const FPS = 30;
const INK = '#141414';
const GREY = '#7A746B';
const MARKER = '#D63A2F';
const MARK = 'Permanent Marker';
const h = delayRender('marker font');
loadFont({family: MARK, url: staticFile('fonts/PermanentMarker-Regular.ttf')}).then(() => continueRender(h)).catch(() => continueRender(h));

const clamp = (x: number) => Math.max(0, Math.min(1, x));
const GRADE = 'contrast(1.04) saturate(1.06) sepia(0.05) brightness(1.01)';

// ------------------------------------------------------------------------------------------------
// Timing (source seconds = output seconds)
// ------------------------------------------------------------------------------------------------
const COLD = {end: 1.7, from: 1.0}; // D0 full screen, playing from 1.0 s of the clip
const PUNCH = [
  {at: 3.02, end: 4.07, s: 1.12},
  {at: 25.04, end: 26.2, s: 1.14},
  {at: 31.84, end: 99, s: 1.08},
];
const PANEL = {in: 4.07, out: 29.0};
type Item = {n: string; name: string; src: string; start: number; end: number; rate?: number; num: string; den: string; scoreAt: number; over?: {num: string; at: number}; tags: {text: string; at: number}[]};
const ITEMS: Item[] = [
  {n: '01', name: 'Plain dahi', src: 'd1', start: 4.07, end: 6.433, num: '5', den: '10', scoreAt: 5.09, tags: []},
  {n: '02', name: 'Dahi + bhuna jeera', src: 'd2', start: 6.433, end: 10.533, num: '10', den: '10', scoreAt: 8.59, tags: [{text: 'gut health', at: 9.81}]},
  {n: '03', name: 'Dahi + 1 banana', src: 'd3', start: 10.533, end: 15.533, num: '10', den: '10', scoreAt: 12.41, tags: [{text: 'weight gain', at: 13.53}, {text: 'muscle recovery', at: 14.53}]},
  {n: '04', name: 'Dahi + 1 tsp roasted flaxseed', src: 'd4', start: 15.533, end: 20.901, num: '10', den: '10', scoreAt: 19.49, tags: [{text: 'menopause', at: 20.27}]},
  {n: '05', name: 'Dahi + soaked methi seeds', src: 'd5', start: 20.901, end: 29.0, rate: 0.97, num: '10', den: '10', scoreAt: 25.04, over: {num: '1000', at: 25.3}, tags: [{text: 'weight loss', at: 25.94}, {text: 'blood sugar', at: 26.88}, {text: 'diabetes', at: 28.3}]},
];
const HOOK = [{w: 'the', at: 2.7}, {w: 'wrong', at: 3.02}, {w: 'way?', at: 3.34}];
const CTA = {comment: 31.98, dahi: 32.44, send: 32.99};
const SUBJECT_FROM = 31.4;
const CAP_HIDE = [{a: 2.65, b: 4.07}, {a: 31.8, b: 99}];

// ------------------------------------------------------------------------------------------------
const punchScale = (t: number) => {
  const p = PUNCH.find((x) => t >= x.at && t < x.end);
  return p ? p.s : 1;
};

/** Her footage (+ the end "DAHI" behind her head), with sharp punch-ins on key words. */
const Her: React.FC<{t: number}> = ({t}) => {
  const s = punchScale(t);
  const origin = '1080px 380px'; // her face
  return (
    <AbsoluteFill style={{scale: `${s}`, transformOrigin: origin, filter: GRADE}}>
      <OffthreadVideo src={staticFile('dahiw/footage_1080.mp4')} muted style={{width: 1920, height: 1080}} />
      {t >= CTA.dahi - 0.05 ? <BehindDahi t={t} /> : null}
      {t >= SUBJECT_FROM ? (
        <Sequence from={Math.round(SUBJECT_FROM * FPS)} layout="none">
          <AbsoluteFill>
            <OffthreadVideo src={staticFile('dahiw/subject_end.webm')} transparent muted style={{width: 1920, height: 1080}} />
          </AbsoluteFill>
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};

/** "DAHI" rises from behind her shoulders, letter by letter. */
const BehindDahi: React.FC<{t: number}> = ({t}) => {
  const LINE = 470; // letters are clipped below this line so they rise out from behind her
  return (
    <AbsoluteFill style={{clipPath: `inset(0 0 ${1080 - LINE}px 0)`}}>
      <div style={{position: 'absolute', left: 1300, top: LINE - 280, display: 'flex', gap: 12}}>
        {'DAHI'.split('').map((ch, i) => {
          const p = popAt(t, CTA.dahi + i * 0.05);
          return (
            <span key={i} style={{fontFamily: ANTON, fontSize: 280, lineHeight: 1, color: INK, display: 'inline-block', translate: `0 ${lerp(Math.min(1.04, p), 300, 0)}px`}}>
              {ch}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Cold open: the spoon dives into the dahi, then a whip-pan to her. */
const ColdOpen: React.FC<{t: number}> = ({t}) => {
  if (t > COLD.end + 0.3) return null;
  const w = tween(t, COLD.end - 0.12, 0.3, EASE_IN); // whip out to the left
  return (
    <AbsoluteFill style={{translate: `${-w * 1920}px 0`, filter: `blur(${Math.sin(Math.min(1, w) * Math.PI) * 28}px) ${GRADE}`}}>
      <OffthreadVideo src={staticFile('dahiw/broll/d0.mp4')} startFrom={Math.round(COLD.from * FPS)} muted style={{width: 1920, height: 1080, scale: '1.04'}} />
    </AbsoluteFill>
  );
};

/** "the wrong way?" on the plain wall to her right. */
const HookText: React.FC<{t: number}> = ({t}) => {
  if (t < HOOK[0].at || t > PANEL.in + 0.25) return null;
  const out = tween(t, PANEL.in - 0.15, 0.25, EASE_IN);
  return (
    <div style={{position: 'absolute', left: 1400, top: 280, width: 500, display: 'flex', flexDirection: 'column', gap: 0, opacity: 1 - out}}>
      {HOOK.map((x) => {
        const p = tween(t, x.at, 0.22, EASE_OUT);
        const big = x.w !== 'the';
        return (
          <span key={x.w} style={{fontFamily: GROT, fontWeight: 800, fontSize: big ? 128 : 62, lineHeight: big ? 0.98 : 1.1, letterSpacing: big ? -3 : 0, color: x.w === 'wrong' ? MARKER : INK, opacity: p, translate: `0 ${lerp(p, 16, 0)}px`}}>
            {x.w}
          </span>
        );
      })}
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// The card: B-roll on top, title, hand-drawn score, benefits.
// ------------------------------------------------------------------------------------------------
const CARD = {x: 64, y: 110, w: 700};
const VID_W = CARD.w - 40;
const VID_H = Math.round((VID_W * 9) / 16);

const Circle: React.FC<{t: number; at: number; w: number; hgt: number}> = ({t, at, w, hgt}) => {
  const p = clamp((t - at) / 0.45);
  if (p <= 0) return null;
  const len = 1000;
  // hand-drawn loop: an ellipse that over-runs its start a little
  const d = `M ${w * 0.08} ${hgt * 0.62} C ${w * 0.02} ${hgt * 0.1}, ${w * 0.82} ${-hgt * 0.06}, ${w * 0.97} ${hgt * 0.38} C ${w * 1.06} ${hgt * 0.78}, ${w * 0.4} ${hgt * 1.06}, ${w * 0.1} ${hgt * 0.8} C ${w * 0.0} ${hgt * 0.7}, ${w * 0.1} ${hgt * 0.2}, ${w * 0.32} ${hgt * 0.1}`;
  return (
    <svg width={w} height={hgt} viewBox={`0 0 ${w} ${hgt}`} style={{position: 'absolute', left: -w * 0.08, top: -hgt * 0.12, overflow: 'visible'}}>
      <path d={d} fill="none" stroke={MARKER} strokeWidth={6} strokeLinecap="round" pathLength={len} strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
    </svg>
  );
};

const Strike: React.FC<{t: number; at: number; w: number}> = ({t, at, w}) => {
  const p = clamp((t - at) / 0.18);
  if (p <= 0) return null;
  return (
    <svg width={w} height={30} viewBox={`0 0 ${w} 30`} style={{position: 'absolute', left: -6, top: 54, overflow: 'visible'}}>
      <path d={`M 0 22 L ${w} 6`} stroke={MARKER} strokeWidth={8} strokeLinecap="round" pathLength={100} strokeDasharray={100} strokeDashoffset={100 * (1 - p)} />
    </svg>
  );
};

const Score: React.FC<{t: number; it: Item}> = ({t, it}) => {
  if (t < it.scoreAt) return null;
  const k = tween(t, it.scoreAt, 0.18, EASE_OUT);
  const over = it.over && t >= it.over.at;
  const ok = it.over ? popAt(t, it.over.at) : 0;
  return (
    <div style={{position: 'relative', display: 'flex', alignItems: 'baseline', gap: 6, opacity: k, minWidth: 300}}>
      <div style={{position: 'relative'}}>
        <span style={{fontFamily: MARK, fontSize: 132, lineHeight: 1, color: INK}}>{it.num}</span>
        {it.over ? <Strike t={t} at={it.over.at - 0.12} w={it.num.length * 78} /> : null}
        {over ? (
          <span style={{position: 'absolute', left: -10, top: -96, fontFamily: MARK, fontSize: 104, lineHeight: 1, color: MARKER, rotate: '-6deg', scale: lerp(Math.min(1.08, ok), 1.8, 1), opacity: Math.min(1, ok * 3), whiteSpace: 'nowrap'}}>{it.over!.num}</span>
        ) : null}
      </div>
      <span style={{fontFamily: MARK, fontSize: 66, color: GREY}}>{`/${it.den}`}</span>
      {!it.over ? <Circle t={t} at={it.scoreAt + 0.08} w={it.num.length > 1 ? 300 : 236} hgt={160} /> : null}
    </div>
  );
};

const Card: React.FC<{t: number}> = ({t}) => {
  if (t < PANEL.in - 0.01 || t > PANEL.out + 0.5) return null;
  const inK = tween(t, PANEL.in, 0.5, EASE_OUT);
  const outK = tween(t, PANEL.out, 0.45, EASE_IN);
  const x = lerp(inK, -CARD.w - 120, 0) - outK * (CARD.w + 160);
  const it = [...ITEMS].reverse().find((i) => t >= i.start) ?? ITEMS[0];
  return (
    <div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, translate: `${x}px 0`, filter: `blur(${(1 - inK + outK) * 6}px)`}}>
      <div style={{background: 'rgba(255,255,255,0.96)', borderRadius: 28, boxShadow: '0 30px 60px -24px rgba(0,0,0,0.45)', padding: 20}}>
        {/* B-roll: the next clip pushes in from the right over the last one */}
        <div style={{position: 'relative', width: VID_W, height: VID_H, borderRadius: 18, overflow: 'hidden', background: '#DDD6CB'}}>
          {ITEMS.map((i, idx) => {
            if (t < i.start - 0.01 || t > i.end + 0.5) return null;
            const p = idx === 0 ? 1 : tween(t, i.start, 0.45, EASE_OUT);
            return (
              <div key={i.n} style={{position: 'absolute', inset: 0, translate: `${lerp(p, VID_W, 0)}px 0`, boxShadow: '-20px 0 30px rgba(0,0,0,0.25)'}}>
                <Sequence from={Math.round(i.start * FPS)} layout="none">
                  <OffthreadVideo src={staticFile(`dahiw/broll/${i.src}.mp4`)} muted playbackRate={i.rate ?? 1} style={{width: VID_W, height: VID_H, objectFit: 'cover', scale: '1.06', transformOrigin: '30% 30%', filter: GRADE}} />
                </Sequence>
              </div>
            );
          })}
        </div>
        <Body t={t} it={it} />
      </div>
    </div>
  );
};

const Body: React.FC<{t: number; it: Item}> = ({t, it}) => {
  const k = tween(t, it.start + 0.1, 0.35, EASE_OUT);
  return (
    <div style={{padding: '18px 10px 4px', minHeight: 250}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 16, opacity: k, translate: `0 ${lerp(k, 12, 0)}px`}}>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 30, color: GREY, letterSpacing: 1}}>{it.n}</span>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: it.name.length > 24 ? 40 : 46, color: INK, letterSpacing: -0.8, lineHeight: 1.1}}>{it.name}</span>
      </div>
      <div style={{display: 'flex', alignItems: 'center', gap: 34, marginTop: it.over ? 100 : 26, paddingLeft: 20}}>
        <Score t={t} it={it} />
        <div style={{display: 'flex', flexDirection: 'column', gap: 6}}>
          {it.tags.map((g) => {
            const p = tween(t, g.at, 0.3, EASE_OUT);
            return t >= g.at ? (
              <span key={g.text} style={{fontFamily: GROT, fontWeight: 700, fontSize: 36, color: INK, opacity: p, translate: `${lerp(p, 14, 0)}px 0`}}>
                <span style={{color: MARKER}}>→ </span>
                {g.text}
              </span>
            ) : null;
          })}
        </div>
      </div>
    </div>
  );
};

/** End line on the plain wall: "comment" ... "I'll send it to you". */
const CtaText: React.FC<{t: number}> = ({t}) => {
  if (t < CTA.comment - 0.05) return null;
  const a = tween(t, CTA.comment, 0.25, EASE_OUT);
  const b = tween(t, CTA.send, 0.3, EASE_OUT);
  return (
    <>
      <div style={{position: 'absolute', left: 1306, top: 96, fontFamily: GROT, fontWeight: 800, fontSize: 64, color: INK, opacity: a, translate: `0 ${lerp(a, 14, 0)}px`}}>comment</div>
      <div style={{position: 'absolute', left: 1306, top: 500, width: 560, fontFamily: GROT, fontWeight: 700, fontSize: 40, color: INK, lineHeight: 1.2, opacity: b, translate: `0 ${lerp(b, 14, 0)}px`}}>
        and I&apos;ll send you the<br />best way to eat it <span style={{color: MARKER}}>→</span>
      </div>
    </>
  );
};

type W = {text: string; start: number; end: number};
const Caps: React.FC<{t: number}> = ({t}) => {
  if (CAP_HIDE.some((x) => t >= x.a && t < x.b) || t < 0.05) return null;
  const chunk = chunkAt(captions as W[][], t);
  if (!chunk) return null;
  const k = tween(t, chunk[0].start - 0.04, 0.12);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 952, display: 'flex', justifyContent: 'center', opacity: k}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 50, color: '#FFFFFF', letterSpacing: -0.5, textShadow: '0 2px 4px rgba(0,0,0,0.55), 0 4px 22px rgba(0,0,0,0.5)'}}>
        {chunk.map((w) => w.text.replace(/"/g, '')).join(' ')}
      </span>
    </div>
  );
};

/** Light film grain so her footage and the clips sit together. */
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{opacity: 0.07, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <svg width={1920} height={1080}>
        <filter id="g">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 30} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width={1920} height={1080} filter="url(#g)" />
      </svg>
    </AbsoluteFill>
  );
};

/** Soft warm light leak (screen blend) at the panel exit and the end. */
const Leak: React.FC<{t: number; at: number; i: number}> = ({t, at, i}) => {
  if (t < at - 0.05 || t > at + 1.2) return null;
  const o = Math.min(tween(t, at - 0.05, 0.25), 1 - tween(t, at + 0.6, 0.6));
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.35 * o}}>
      <Sequence from={Math.round((at - 0.05) * FPS)} layout="none">
        <OffthreadVideo src={staticFile(`ads/leak_${i}.mp4`)} muted style={{width: 1920, height: 1080, objectFit: 'cover'}} />
      </Sequence>
    </AbsoluteFill>
  );
};

export const DahiWide: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Her t={t} />
      <AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(0,0,0,0) 74%, rgba(0,0,0,0.32) 100%)'}} />
      <HookText t={t} />
      <Card t={t} />
      <CtaText t={t} />
      <Caps t={t} />
      <ColdOpen t={t} />
      <Leak t={t} at={PANEL.out} i={1} />
      <Grain />
    </AbsoluteFill>
  );
};
