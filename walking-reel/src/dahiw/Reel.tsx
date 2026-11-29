import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import {ANTON, chunkAt} from '../series/kit2';
import {GROT} from '../ads/extras';
import captions from './captions.json';
import timemap from './timemap.json';

/**
 * Dahi video, 16:9 (1920x1080), ~34 s, no music.
 * Her footage is graded and reframed so she sits centred (footage_graded.mp4, built per take).
 * Each dahi: the B-roll cuts in full screen with a quiet title while she names it, then back to her
 * for the score (style A: big white number bottom-left with a small label). Hard cuts with a short
 * zoom-blur in and a soft blur out; punch-ins on key words; clean sentence-case subtitles.
 */
export const DAHIW_FRAMES = (timemap as {frames: number}).frames;
const FPS = 30;
const W = '#FFFFFF';
const clamp = (x: number) => Math.max(0, Math.min(1, x));

const COLD = {end: 1.7, from: 1.0};
const PUNCH = [
  {at: 3.02, end: 4.07, s: 1.07},
  {at: 25.04, end: 26.4, s: 1.1},
  {at: 31.84, end: 99, s: 1.06},
];
type Cut = {src: string; start: number; end: number; n: string; title: string; zoom?: number};
const CUTS: Cut[] = [
  {src: 'd2', start: 6.433, end: 8.59, n: '02', title: 'Dahi + Bhuna Jeera'},
  {src: 'd3', start: 10.533, end: 12.41, n: '03', title: 'Dahi + 1 Banana'},
  {src: 'd4', start: 15.533, end: 18.6, n: '04', title: 'Dahi + Roasted Flaxseed'},
  {src: 'd5', start: 20.901, end: 23.9, n: '05', title: 'Dahi + Soaked Methi Seeds'},
];
type Score = {label: string; at: number; until: number; num: number; to?: number};
const SCORES: Score[] = [
  {label: 'Plain Dahi', at: 5.09, until: 6.433, num: 5},
  {label: 'Bhuna Jeera', at: 8.59, until: 10.533, num: 10},
  {label: 'Banana', at: 12.41, until: 15.533, num: 10},
  {label: 'Roasted Flaxseed', at: 19.49, until: 20.901, num: 10},
  {label: 'Soaked Methi Seeds', at: 25.04, until: 29.0, num: 10, to: 1000},
];
const FIRST_TITLE = {at: 4.07, until: 5.0, n: '01', title: 'Plain Dahi'};
const CTA = {label: 31.98, word: 32.44};
const END = 33.77;

const punchScale = (t: number) => PUNCH.find((x) => t >= x.at && t < x.end)?.s ?? 1;

/** Her (graded, centred) with sharp punch-ins on key words. */
const Her: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{scale: `${punchScale(t)}`, transformOrigin: '960px 440px'}}>
    <OffthreadVideo src={staticFile('dahiw/footage_graded.mp4')} muted style={{width: 1920, height: 1080}} />
  </AbsoluteFill>
);

/** Cold open: the spoon dives into the dahi, then a whip-pan to her. */
const ColdOpen: React.FC<{t: number}> = ({t}) => {
  if (t > COLD.end + 0.3) return null;
  const w = tween(t, COLD.end - 0.12, 0.3, EASE_IN);
  return (
    <AbsoluteFill style={{translate: `${-w * 1920}px 0`, filter: `blur(${Math.sin(Math.min(1, w) * Math.PI) * 28}px)`}}>
      <OffthreadVideo src={staticFile('dahiw/broll/d0.mp4')} startFrom={Math.round(COLD.from * FPS)} muted style={{width: 1920, height: 1080, scale: '1.2', transformOrigin: '30% 30%'}} />
    </AbsoluteFill>
  );
};

/** Quiet editorial title, bottom-left: "02 / 05" + name. */
const Title: React.FC<{t: number; at: number; until: number; n: string; title: string}> = ({t, at, until, n, title}) => {
  if (t < at + 0.15 || t > until) return null;
  const k = tween(t, at + 0.15, 0.4, EASE_OUT);
  const o = 1 - tween(t, until - 0.2, 0.2, EASE_IN);
  return (
    <div style={{position: 'absolute', left: 96, bottom: 150, display: 'flex', flexDirection: 'column', gap: 10, opacity: k * o}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, translate: `${lerp(k, -12, 0)}px 0`}}>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 26, letterSpacing: 6, color: 'rgba(255,255,255,0.85)'}}>{`${n} / 05`}</span>
        <div style={{width: lerp(k, 0, 60), height: 2, background: 'rgba(255,255,255,0.6)'}} />
      </div>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 76, lineHeight: 1, color: W, letterSpacing: -1.5, textShadow: '0 2px 14px rgba(0,0,0,0.35)', translate: `0 ${lerp(k, 14, 0)}px`}}>{title}</span>
    </div>
  );
};

/** Full-screen B-roll: zoom-blur in on the cut, soft blur out back to her. */
const Broll: React.FC<{t: number}> = ({t}) => (
  <>
    {CUTS.map((c) => {
      if (t < c.start - 0.01 || t > c.end + 0.01) return null;
      const p = tween(t, c.start, 0.3, EASE_OUT);
      const out = tween(t, c.end - 0.18, 0.18, EASE_IN);
      return (
        <AbsoluteFill key={c.src} style={{opacity: Math.min(1, p * 3) * (1 - out), filter: `blur(${(1 - p) * 12 + out * 10}px)`}}>
          <AbsoluteFill style={{scale: `${lerp(p, 1.12, 1) * lerp(clamp((t - c.start) / (c.end - c.start)), 1.0, 1.04)}`}}>
            <Sequence from={Math.round(c.start * FPS)} layout="none">
              <OffthreadVideo src={staticFile(`dahiw/broll/${c.src}.mp4`)} muted style={{width: 1920, height: 1080, filter: 'contrast(1.05) saturate(1.05)', scale: '1.2', transformOrigin: '30% 30%'}} /> {/* pushes the bottom-right (Flow watermark) corner out of frame */}
            </Sequence>
          </AbsoluteFill>
          <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 40%)'}} />
          <Title t={t} at={c.start} until={c.end} n={c.n} title={c.title} />
        </AbsoluteFill>
      );
    })}
  </>
);

/** Score, style A: big white number bottom-left with a small label; "1000" counts up from 10. */
const ScoreA: React.FC<{t: number}> = ({t}) => {
  const s = SCORES.find((x) => t >= x.at && t < x.until);
  if (!s) return null;
  const k = tween(t, s.at, 0.35, EASE_OUT);
  const o = 1 - tween(t, s.until - 0.2, 0.2, EASE_IN);
  let num = s.num;
  if (s.to) {
    const steps = [10, 100, 1000];
    const i = Math.min(2, Math.floor(clamp((t - s.at - 0.25) / 0.5) * 3));
    num = t < s.at + 0.25 ? 10 : steps[i];
  }
  const big = s.to && num === s.to;
  return (
    <>
      <AbsoluteFill style={{background: 'linear-gradient(to top right, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 45%)', opacity: k * o}} />
      <div style={{position: 'absolute', left: 96, bottom: 150, display: 'flex', flexDirection: 'column', opacity: k * o, translate: `0 ${lerp(k, 18, 0)}px`}}>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 28, letterSpacing: 1, color: 'rgba(255,255,255,0.9)'}}>{s.label}</span>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 8}}>
          <span style={{fontFamily: ANTON, fontSize: 200, lineHeight: 1, color: W, opacity: big ? lerp(tween(t, s.at + 0.75, 0.15), 0.6, 1) : 1}}>{num}</span>
          <span style={{fontFamily: ANTON, fontSize: 80, color: 'rgba(255,255,255,0.65)'}}>/10</span>
        </div>
      </div>
    </>
  );
};

/** Plain Dahi has no cutaway: its title sits on her shot before the score. */
const FirstTitle: React.FC<{t: number}> = ({t}) =>
  t >= FIRST_TITLE.at && t < FIRST_TITLE.until ? (
    <>
      <AbsoluteFill style={{background: 'linear-gradient(to top right, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 45%)', opacity: tween(t, FIRST_TITLE.at, 0.3)}} />
      <Title t={t} at={FIRST_TITLE.at - 0.15} until={FIRST_TITLE.until} n={FIRST_TITLE.n} title={FIRST_TITLE.title} />
    </>
  ) : null;

/** End: "Comment" + big "DAHI", same type as the scores. */
const CtaA: React.FC<{t: number}> = ({t}) => {
  if (t < CTA.label) return null;
  const a = tween(t, CTA.label, 0.3, EASE_OUT);
  const b = tween(t, CTA.word, 0.35, EASE_OUT);
  return (
    <>
      <AbsoluteFill style={{background: 'linear-gradient(to top right, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 45%)', opacity: a}} />
      <div style={{position: 'absolute', left: 96, bottom: 150, display: 'flex', flexDirection: 'column'}}>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 30, color: 'rgba(255,255,255,0.9)', opacity: a}}>Comment</span>
        <span style={{fontFamily: ANTON, fontSize: 200, lineHeight: 1, color: W, opacity: b, translate: `0 ${lerp(b, 20, 0)}px`}}>DAHI</span>
      </div>
    </>
  );
};

type Wd = {text: string; start: number; end: number};
const Caps: React.FC<{t: number}> = ({t}) => {
  if (t < COLD.end + 0.15 || CUTS.some((c) => t >= c.start - 0.05 && t < c.end)) return null; // no subtitles over B-roll
  const chunk = chunkAt(captions as Wd[][], t);
  if (!chunk) return null;
  const k = tween(t, chunk[0].start - 0.04, 0.12);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 64, display: 'flex', justifyContent: 'center', opacity: k}}>
      <span style={{fontFamily: GROT, fontWeight: 600, fontSize: 46, color: W, textShadow: '0 2px 10px rgba(0,0,0,0.65)'}}>{chunk.map((w) => w.text).join(' ')}</span>
    </div>
  );
};

/** Soft warm flash when the score jumps to 1000. */
const Flash: React.FC<{t: number; at: number}> = ({t, at}) =>
  t >= at - 0.02 && t < at + 0.4 ? <AbsoluteFill style={{background: '#FFF4E0', mixBlendMode: 'screen', opacity: 0.38 * (1 - tween(t, at, 0.35, EASE_OUT))}} /> : null;

/** Light film grain so her footage and the clips sit together. */
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{opacity: 0.06, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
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

export const DahiWide: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Her t={t} />
      <FirstTitle t={t} />
      <ScoreA t={t} />
      <CtaA t={t} />
      <Broll t={t} />
      <ColdOpen t={t} />
      <Caps t={t} />
      <Flash t={t} at={25.04 + 0.75} />
      <Grain />
      <AbsoluteFill style={{background: '#000', opacity: tween(t, END - 0.35, 0.35)}} />
    </AbsoluteFill>
  );
};
