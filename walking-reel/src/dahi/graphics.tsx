import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {useT} from '../explainer/kit';
import {EASE_IN, EASE_OUT, SERIF, lerp, tween} from '../theme';
import {ANTON, popAt} from '../series/kit2';
import {BRAND, GROT, MixWord} from '../ads/extras';
import {Slot} from '../b3/slot';
import {CTA_AT, HOOK, RATINGS, SPLIT} from './config';

const INK = '#141414';
const RED = '#E5484D';
const shadow = '0 18px 36px -14px rgba(0,0,0,0.55)';

/** H1: "Eating your dahi the" on one line, then "WRONG WAY?" (WRONG in red), on the wall above her. */
export const Hook: React.FC = () => {
  const t = useT();
  if (t < HOOK.lead - 0.05 || t > HOOK.end + 0.3) return null;
  const o = 1 - tween(t, HOOK.end, 0.25, EASE_IN);
  const glow = '0 0 34px rgba(255,255,255,0.95), 0 0 10px rgba(255,255,255,0.85)';
  const rise = (at: number) => {
    const p = tween(t, at - 0.04, 0.28, EASE_OUT);
    return {opacity: p, translate: `0 ${lerp(p, 18, 0)}px`, display: 'inline-block'} as React.CSSProperties;
  };
  const pop = (at: number) => {
    const k = popAt(t, at);
    return {opacity: Math.min(1, k * 3), scale: lerp(Math.min(1.06, k), 1.35, 1), display: 'inline-block'} as React.CSSProperties;
  };
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 270, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 16}}>
          <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 56, color: INK, textShadow: glow, ...rise(HOOK.lead)}}>Eating your dahi</span>
          <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 80, color: INK, textShadow: glow, ...rise(2.7)}}>the</span>
        </div>
        <div style={{display: 'flex', gap: 26, alignItems: 'baseline'}}>
          <span style={{fontFamily: ANTON, fontSize: 200, lineHeight: 1, color: RED, ...pop(HOOK.at)}}>WRONG</span>
          <span style={{fontFamily: ANTON, fontSize: 200, lineHeight: 1, color: INK, ...pop(HOOK.way)}}>WAY?</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Dish video (the user's B-roll), filling the top panel; zoomed slightly so the bottom-right
 *  (Flow watermark) corner sits outside the frame. Plays from the rating's start. */
const DishVideo: React.FC<{src: string; t: number; start: number}> = ({src, t, start}) => {
  const z = 1.2 + 0.04 * tween(t, start, 4, EASE_OUT);
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', background: '#2A231D'}}>
      <Sequence from={Math.round(start * 30)} layout="none">
        <OffthreadVideo src={staticFile(src)} muted style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', scale: `${z}`, transformOrigin: '42% 38%'}} />
      </Sequence>
    </div>
  );
};

/** Dish photo, set lower in the panel: the frame extends upward with a soft blurred copy of the photo's top. */
const DROP = 150;
const DishPhoto: React.FC<{img: string; t: number; start: number}> = ({img, t, start}) => {
  const z = 1.06 + 0.04 * tween(t, start, 4, EASE_OUT); // gentle push-in while it is on screen
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', background: '#2A231D'}}>
      <Img src={staticFile(img)} style={{position: 'absolute', left: -40, top: -60, width: 1160, height: 780, objectFit: 'cover', objectPosition: 'top', filter: 'blur(28px) brightness(0.92)', scale: '1.15'}} />
      <Img src={staticFile(img)} style={{position: 'absolute', left: -60, top: DROP, width: 1200, height: 800, objectFit: 'cover', scale: `${z}`, transformOrigin: '50% 30%',
        WebkitMaskImage: 'linear-gradient(to bottom, transparent 0px, black 110px)', maskImage: 'linear-gradient(to bottom, transparent 0px, black 110px)'}} />
    </div>
  );
};

/** Score: big white number bottom-right of the video ("1000" counts up from 10). */
const CornerScore: React.FC<{t: number; at: number; score: string}> = ({t, at, score}) => {
  const [num, den] = score.split('/');
  const k = tween(t, at, 0.3, EASE_OUT);
  let shown = num;
  if (num === '1000') shown = t < at + 0.25 ? '10' : t < at + 0.67 ? '100' : '1000';
  return (
    <div style={{position: 'absolute', right: 50, bottom: 40, display: 'flex', alignItems: 'baseline', gap: 6, opacity: k, translate: `0 ${lerp(k, 18, 0)}px`}}>
      <span style={{fontFamily: ANTON, fontSize: 170, lineHeight: 1, color: '#FFFFFF', textShadow: '0 4px 20px rgba(0,0,0,0.35)'}}>{shown}</span>
      <span style={{fontFamily: ANTON, fontSize: 70, color: 'rgba(255,255,255,0.7)'}}>{`/${den}`}</span>
    </div>
  );
};

/** Split screen: the dish photo on top, her below; name, score and benefit tags on the photo. */
export const RatingPanel: React.FC = () => {
  const t = useT();
  if (t < SPLIT.start - 0.01 || t > SPLIT.end + 0.4) return null;
  const inK = tween(t, SPLIT.start, 0.4, EASE_OUT);
  const outK = tween(t, SPLIT.end, 0.4, EASE_OUT);
  const H = SPLIT.panel;
  return (
    <AbsoluteFill style={{clipPath: `inset(0 0 ${1920 - H * Math.min(inK, 1 - outK)}px 0)`}}>
      {RATINGS.map((r, i) => {
        if (t < r.start - 0.01 || t > r.end + 0.45) return null;
        const sl = i === 0 ? 1 : tween(t, r.start, 0.45, EASE_OUT); // next photo slides in over the last
        const k = popAt(t, r.scoreAt);
        const nameK = tween(t, r.start + 0.15, 0.35, EASE_OUT);
        return (
          <div key={r.n} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: H, translate: `${lerp(sl, 1080, 0)}px 0`}}>
            {r.vid ? <DishVideo src={r.vid} t={t} start={r.start} /> : r.img ? <DishPhoto img={r.img} t={t} start={r.start} /> : <Slot img={r.img} n={r.n} label={r.name} style={{position: 'absolute', inset: 0}} />}
            <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 360, background: 'linear-gradient(to top, rgba(0,0,0,0.72), rgba(0,0,0,0))'}} />
            <div style={{position: 'absolute', left: 54, right: 470, bottom: 46, display: 'flex', flexDirection: 'column', gap: 12, opacity: nameK, translate: `0 ${lerp(nameK, 16, 0)}px`}}>
              <div style={{display: 'flex', flexWrap: 'wrap', gap: 10}}>
                {r.tags.map((g) =>
                  t >= g.at ? (
                    <span key={g.text} style={{padding: '6px 16px', borderRadius: 999, background: BRAND, fontFamily: GROT, fontWeight: 800, fontSize: 30, color: '#FFFFFF', scale: lerp(Math.min(1.06, popAt(t, g.at)), 0.6, 1)}}>{g.text}</span>
                  ) : null,
                )}
              </div>
              <span style={{fontFamily: GROT, fontWeight: 800, fontSize: r.name.length > 20 ? 50 : 62, lineHeight: 1.05, color: '#FFFFFF', textShadow: '0 2px 10px rgba(0,0,0,0.5)', whiteSpace: 'pre-line'}}>{r.name}</span>
            </div>
            {t >= r.scoreAt ? <CornerScore t={t} at={r.scoreAt} score={r.score} /> : null}
            <div style={{position: 'absolute', left: 54, top: 290, padding: '6px 14px', background: 'rgba(20,20,20,0.75)', borderRadius: 8}}>
              <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 26, letterSpacing: 3, color: '#FFFFFF'}}>{`${r.n} / 5`}</span>
            </div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 0, right: 0, top: H - 6, height: 6, background: '#FFFFFF'}} />
    </AbsoluteFill>
  );
};

/** "just comment DAHI": small spaced COMMENT on top; big black DAHI rises behind her head (config.behind). */
export const Cta: React.FC = () => {
  const t = useT();
  if (t < CTA_AT) return null;
  const s = tween(t, CTA_AT, 0.3, EASE_OUT);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 326, display: 'flex', justifyContent: 'center', opacity: s, translate: `0 ${lerp(s, -10, 0)}px`}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 52, letterSpacing: 16, color: INK, textShadow: '0 0 30px rgba(255,255,255,0.9)'}}>COMMENT</span>
    </div>
  );
};
export const HIDE = [{start: SPLIT.start - 0.05, end: SPLIT.end + 0.3}, {start: HOOK.lead - 0.05, end: HOOK.end}, {start: CTA_AT - 0.3, end: 999}];
