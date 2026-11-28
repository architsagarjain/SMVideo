import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {useT} from '../explainer/kit';
import {EASE_IN, EASE_OUT, SERIF, lerp, tween} from '../theme';
import {ANTON, popAt} from '../series/kit2';
import {GROT} from '../ads/extras';
import {BOARD, BROLL, CUBES, RANKS, boardEnd} from './config';

const INK = '#141414';
const COCOA = '#3B2418';
const GOLD = '#E4A11B';
const RED = '#E5484D';
const CREAM = '#F3EEE6';
const FPS = 30;
const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const clamp = (x: number) => Math.max(0, Math.min(1, x));

// ---------------------------------------------------------------------------------------------
// Ranking board: full-screen leaderboard that flashes in at the start of every rank.
// Rows fill from #10 upward; the top three stay "?" until revealed.
// ---------------------------------------------------------------------------------------------
const ROW_TOP = 372;
const ROW_H = 128;
const ROW_GAP = 10;
const ROW_X = 50;
const BADGE = 84;
const THUMB = 108;
const rowY = (r: number) => ROW_TOP + (r - 1) * (ROW_H + ROW_GAP);
const THUMB_X = ROW_X + 20 + BADGE + 18; // left of the thumbnail inside its row
const MEDAL: Record<number, [string, string]> = {1: ['#F6CF5C', '#D6961A'], 2: ['#E4E4E4', '#AEB0B4'], 3: ['#E9AE7A', '#B06A36']};
const badgeBg = (r: number) => (MEDAL[r] ? `linear-gradient(145deg, ${MEDAL[r][0]}, ${MEDAL[r][1]})` : `linear-gradient(145deg, #5A3A28, ${COCOA})`);
const accentOf = (r: number) => (MEDAL[r] ? MEDAL[r][1] : COCOA);

/** The full pack on a cream tile (never cropped). */
const Pack: React.FC<{img?: string; size: number; radius: number; pad?: number; style?: React.CSSProperties}> = ({img, size, radius, pad = 6, style}) => (
  <div style={{width: size, height: size, borderRadius: radius, overflow: 'hidden', background: '#F3EEE6', flexShrink: 0, padding: pad, boxSizing: 'border-box', ...style}}>
    {img ? <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'contain'}} /> : null}
  </div>
);

const Badge: React.FC<{r: number; empty?: boolean; cur?: boolean}> = ({r, empty, cur}) => (
  <div style={{width: BADGE, height: BADGE, borderRadius: '50%', flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center',
    background: empty ? (cur ? 'rgba(59,36,24,0.18)' : 'rgba(59,36,24,0.08)') : badgeBg(r), boxShadow: empty ? 'none' : 'inset 0 -4px 8px rgba(0,0,0,0.18), 0 6px 14px -6px rgba(0,0,0,0.45)'}}>
    <span style={{fontFamily: ANTON, fontSize: 46, lineHeight: 1, color: empty ? 'rgba(59,36,24,0.35)' : r <= 3 ? '#2A1A10' : '#FFFFFF'}}>{r}</span>
  </div>
);

const Row: React.FC<{r: number; t: number; cur: number; landAt: number}> = ({r, t, cur, landAt}) => {
  const rk = RANKS.find((x) => x.r === r)!;
  const filled = r > cur || (r === cur && t >= landAt);
  const isCur = r === cur;
  const k = isCur ? popAt(t, landAt) : 1;
  const accent = accentOf(r);
  const base: React.CSSProperties = {position: 'absolute', left: ROW_X, right: ROW_X, top: rowY(r), height: ROW_H, borderRadius: 24, display: 'flex', alignItems: 'center', padding: '0 20px', gap: 18, boxSizing: 'border-box'};
  if (!filled) {
    return (
      <div style={{...base, background: isCur ? 'rgba(255,255,255,0.75)' : 'rgba(255,255,255,0.42)', boxShadow: isCur ? `0 0 0 3px ${accent}` : 'none'}}>
        <Badge r={r} empty cur={isCur} />
        <div style={{width: THUMB, height: THUMB, borderRadius: 16, background: 'rgba(59,36,24,0.06)'}} />
        {r <= 3 ? (
          <span style={{fontFamily: ANTON, fontSize: 60, color: 'rgba(59,36,24,0.22)'}}>?</span>
        ) : (
          <div style={{display: 'flex', flexDirection: 'column', gap: 12}}>
            <div style={{width: 300, height: 20, borderRadius: 10, background: 'rgba(59,36,24,0.07)'}} />
            <div style={{width: 180, height: 14, borderRadius: 7, background: 'rgba(59,36,24,0.05)'}} />
          </div>
        )}
      </div>
    );
  }
  const pct = rk.pct ? parseInt(rk.pct, 10) : 0;
  const bar = isCur ? tween(t, landAt + 0.1, 0.6, EASE_OUT) : 1;
  return (
    <div style={{...base, background: '#FFFFFF', boxShadow: isCur ? `0 0 0 4px ${accent}, 0 20px 36px -14px rgba(0,0,0,0.45)` : '0 10px 22px -14px rgba(0,0,0,0.35)', scale: isCur ? lerp(Math.min(1.04, k), 1.08, 1) : 1, overflow: 'hidden'}}>
      {MEDAL[r] ? <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 8, background: badgeBg(r)}} /> : null}
      <Badge r={r} />
      <Pack img={rk.img} size={THUMB} radius={16} />
      <div style={{flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', gap: 10}}>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: rk.brand.length > 15 ? 40 : 46, lineHeight: 1, color: INK, letterSpacing: -0.6, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{rk.brand}</span>
        {pct ? (
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <div style={{width: 240, height: 10, borderRadius: 5, background: '#EFE8DD', overflow: 'hidden'}}>
              <div style={{width: `${pct * bar}%`, height: '100%', borderRadius: 5, background: `linear-gradient(90deg, #7A4A2E, ${COCOA})`}} />
            </div>
            <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 24, color: '#6F6458'}}>{`${rk.pct} cacao`}</span>
          </div>
        ) : null}
      </div>
    </div>
  );
};

export const Board: React.FC = () => {
  const t = useT();
  const cur = BOARD.find((b) => t >= b.in && t < b.out + 0.35);
  if (!cur) return null;
  const r = cur.r;
  const rk = RANKS.find((x) => x.r === r)!;
  const enter = tween(t, cur.in, 0.45, EASE_OUT);
  const exit = tween(t, cur.out, 0.32, EASE_IN);
  const flyAt = cur.fly;
  const landAt = flyAt + 0.5;
  const top = r === 1;
  // flying pack: grows in at centre, then flies into its slot
  const grow = popAt(t, flyAt - 0.35);
  const f = ease(clamp((t - flyAt) / 0.5));
  const big = 560;
  const sx = lerp(f, 540, THUMB_X + THUMB / 2);
  const sy = lerp(f, 1080, rowY(r) + ROW_H / 2);
  const size = lerp(f, big, THUMB);
  const dim = top ? Math.min(tween(t, cur.in + 0.3, 0.4), 1 - tween(t, landAt + 0.1, 0.4)) : 0;
  return (
    <>
      <AbsoluteFill style={{translate: `0 ${(1 - enter) * 1920 - exit * 1920}px`, boxShadow: '0 -30px 60px rgba(0,0,0,0.25)'}}>
        <AbsoluteFill style={{background: `radial-gradient(120% 70% at 50% 20%, #FBF8F2 0%, ${CREAM} 60%, #E9E1D3 100%)`}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 150, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
          <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 24, letterSpacing: 7, color: '#8A7A6A'}}>BHAVIKA&apos;S RANKING</span>
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            <span style={{fontFamily: ANTON, fontSize: 116, lineHeight: 0.9, color: INK}}>TOP 10</span>
            <div style={{width: 3, height: 84, background: COCOA, opacity: 0.25}} />
            <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 38, lineHeight: 1.05, color: COCOA, letterSpacing: -0.5}}>Dark chocolates<br />in India</span>
          </div>
        </div>
        {RANKS.map((x) => (
          <Row key={x.r} r={x.r} t={t} cur={r} landAt={landAt} />
        ))}
        {top ? (
          <AbsoluteFill style={{opacity: dim, background: `radial-gradient(60% 9% at 50% ${((rowY(1) + ROW_H / 2) / 1920) * 100}%, rgba(255,236,170,0.0) 0%, rgba(10,6,4,0.82) 100%)`}} />
        ) : null}
        {t >= flyAt - 0.35 && t < landAt ? (
          <div style={{position: 'absolute', left: sx - size / 2, top: sy - size / 2, scale: f > 0 ? 1 : lerp(Math.min(1.05, grow), 0.4, 1), opacity: Math.min(1, grow * 3), filter: `drop-shadow(0 ${lerp(f, 40, 8)}px ${lerp(f, 60, 14)}px rgba(0,0,0,0.45))`}}>
            <Pack img={rk.img} size={size} radius={lerp(f, 36, 16)} pad={lerp(f, 24, 6)} />
          </div>
        ) : null}
        {top ? <Burst t={t} at={landAt} y={rowY(1) + ROW_H / 2} /> : null}
      </AbsoluteFill>
    </>
  );
};

/** Gold rays + confetti when #1 lands. */
const Burst: React.FC<{t: number; at: number; y: number}> = ({t, at, y}) => {
  if (t < at) return null;
  const p = t - at;
  const ray = tween(t, at, 0.5, EASE_OUT);
  const o = 1 - tween(t, at + 0.9, 0.6);
  const bits = Array.from({length: 46}, (_, i) => {
    const a = (i * 137.5 * Math.PI) / 180;
    const v = 520 + ((i * 53) % 9) * 70;
    return {x: Math.cos(a) * v * Math.min(p, 1.2), y: Math.sin(a) * v * Math.min(p, 1.2) * 0.7 + 900 * p * p, c: ['#E4A11B', '#3B2418', '#F5D27A', '#E5484D', '#4CC75A'][i % 5], r: (i * 47) % 360};
  });
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity: o}}>
      <div style={{position: 'absolute', left: 540 - 700, top: y - 700, width: 1400, height: 1400, borderRadius: '50%', background: 'repeating-conic-gradient(rgba(255,214,110,0.45) 0deg 6deg, rgba(255,214,110,0) 6deg 18deg)', scale: lerp(ray, 0.2, 1), rotate: `${p * 20}deg`, maskImage: 'radial-gradient(circle, black 10%, transparent 65%)', WebkitMaskImage: 'radial-gradient(circle, black 10%, transparent 65%)'}} />
      {bits.map((b, i) => (
        <div key={i} style={{position: 'absolute', left: 540 + b.x, top: y + b.y, width: 16, height: 26, borderRadius: 4, background: b.c, rotate: `${b.r + p * 400}deg`}} />
      ))}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------------------------
// Full-screen B-roll with varied transitions and a white label pill (black text).
// ---------------------------------------------------------------------------------------------
export type Tr = 'zoom' | 'wipe' | 'iris' | 'slide' | 'none';
export const Broll: React.FC = () => {
  const t = useT();
  return (
    <>
      {BROLL.map((b, i) => {
        const hold = boardEnd(b.end); // when the next thing is a board, stay until its curtain has covered us
        const until = hold ?? b.end;
        if (t < b.start - 0.01 || t > until + 0.25) return null;
        const p = tween(t, b.start, 0.32, EASE_OUT);
        const out = hold ? 0 : tween(t, b.end - 0.2, 0.22, EASE_IN);
        const tr = b.tr ?? 'zoom';
        const style: React.CSSProperties = {};
        if (tr === 'zoom') Object.assign(style, {scale: lerp(p, 1.35, 1), filter: `blur(${(1 - p) * 16}px)`, opacity: Math.min(1, p * 2.5)});
        if (tr === 'wipe') Object.assign(style, {clipPath: `inset(0 ${lerp(p, 100, 0)}% 0 0)`});
        if (tr === 'iris') Object.assign(style, {clipPath: `circle(${lerp(p, 0, 120)}% at 50% 55%)`});
        if (tr === 'slide') Object.assign(style, {translate: `0 ${lerp(p, 1920, 0)}px`});
        const push = lerp(clamp((t - b.start) / Math.max(1, until - b.start)), 1.02, 1.1);
        return (
          <AbsoluteFill key={i} style={{...style, opacity: (style.opacity as number ?? 1) * (1 - out)}}>
            <AbsoluteFill style={{scale: push * (1 + out * 0.08)}}>
              <Sequence from={Math.round(b.start * FPS)} durationInFrames={Math.round((until + 0.3 - b.start) * FPS)} layout="none">
                <OffthreadVideo src={staticFile(`choc/broll/${b.src}.mp4`)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
              </Sequence>
            </AbsoluteFill>
            <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 55%, rgba(0,0,0,0.28) 100%)'}} />
            {b.label ? <Label t={t} at={b.labelAt ?? b.start + 0.25} text={b.label} /> : null}
            {b.myth ? <MythCard t={t} /> : null}
          </AbsoluteFill>
        );
      })}
    </>
  );
};

const Label: React.FC<{t: number; at: number; text: string}> = ({t, at, text}) => {
  const k = popAt(t, at);
  if (t < at) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1330, display: 'flex', justifyContent: 'center'}}>
      <div style={{padding: '16px 34px', borderRadius: 18, background: '#FFFFFF', boxShadow: '0 18px 40px -14px rgba(0,0,0,0.6)', scale: lerp(Math.min(1.06, k), 0.6, 1), opacity: Math.min(1, k * 3)}}>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 54, color: INK, letterSpacing: -1, whiteSpace: 'nowrap'}}>{text}</span>
      </div>
    </div>
  );
};

/** "Higher cacao % ≠ fewer calories" over the chocolate pour. */
const MythCard: React.FC<{t: number}> = ({t}) => {
  const k = popAt(t, 90.75);
  const x = popAt(t, 92.45);
  const f = popAt(t, 93.0);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: 1150, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8, padding: '34px 30px', borderRadius: 28, background: '#FFFFFF', boxShadow: '0 22px 50px -16px rgba(0,0,0,0.6)', scale: lerp(Math.min(1.05, k), 0.7, 1), opacity: Math.min(1, k * 3)}}>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 70, color: INK, letterSpacing: -1.5}}>Higher cacao %</span>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, height: 96}}>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 100, color: RED, scale: lerp(Math.min(1.1, x), 2.2, 1), opacity: t >= 92.45 ? Math.min(1, x * 3) : 0}}>≠</span>
        <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 76, color: COCOA, opacity: Math.min(1, f * 3), translate: `0 ${lerp(Math.min(1, f), 14, 0)}px`}}>fewer calories</span>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------------------------------------
// "21 g sugar per 100 g" - five sugar cubes drop onto a cream card.
// ---------------------------------------------------------------------------------------------
const Cube: React.FC<{t: number; at: number; x: number; y: number}> = ({t, at, x, y}) => {
  if (t < at) return null;
  const p = clamp((t - at) / 0.42);
  const bounce = p < 1 ? 1 - Math.abs(Math.cos(p * Math.PI * 1.5)) * (1 - p) : 1;
  const yy = lerp(Math.min(1, (t - at) / 0.28), -700, 0) + (1 - bounce) * -40;
  const S = 120;
  return (
    <div style={{position: 'absolute', left: x - S / 2, top: y - S + yy, width: S, height: S, rotate: `${((at * 1000) % 7) - 3}deg`}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: 14, background: 'linear-gradient(145deg, #FFFFFF 0%, #F3F0EA 50%, #CFC7B8 100%)', border: '2px solid rgba(60,40,30,0.18)', boxShadow: 'inset -8px -10px 16px rgba(0,0,0,0.12), 0 16px 22px -8px rgba(0,0,0,0.55)'}} />
      <div style={{position: 'absolute', inset: 10, borderRadius: 8, backgroundImage: 'radial-gradient(rgba(0,0,0,0.07) 1.5px, transparent 2px)', backgroundSize: '12px 12px'}} />
    </div>
  );
};

export const SugarCubes: React.FC = () => {
  const t = useT();
  if (t < CUBES.start - 0.01 || t > CUBES.end + 0.5) return null;
  const p = tween(t, CUBES.start, 0.3, EASE_OUT);
  const out = 0;
  const k = popAt(t, CUBES.start + 0.12);
  const xs = [300, 420, 540, 660, 780];
  return (
    <AbsoluteFill style={{clipPath: `circle(${lerp(p, 0, 120)}% at 50% 50%)`, translate: `${-out * 1080}px 0`}}>
      <AbsoluteFill style={{background: `radial-gradient(120% 70% at 50% 30%, #FBF8F2 0%, ${CREAM} 60%, #E9E1D3 100%)`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 470, display: 'flex', flexDirection: 'column', alignItems: 'center', scale: lerp(Math.min(1.05, k), 0.7, 1), opacity: Math.min(1, k * 3)}}>
        <span style={{fontFamily: ANTON, fontSize: 240, lineHeight: 1, color: INK}}>21 g</span>
        <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 66, color: COCOA}}>sugar per 100 g</span>
      </div>
      <div style={{position: 'absolute', left: 190, right: 190, top: 1225, height: 46, borderRadius: 23, background: 'linear-gradient(180deg, #4A2E20, #2A170E)', boxShadow: '0 20px 30px -14px rgba(0,0,0,0.5)', opacity: tween(t, CUBES.start + 0.2, 0.25)}} />
      {xs.map((x, i) => (
        <Cube key={i} t={t} at={CUBES.start + 0.35 + i * 0.16} x={x} y={1240} />
      ))}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1320, display: 'flex', justifyContent: 'center', opacity: tween(t, CUBES.start + 1.15, 0.3)}}>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 50, color: INK}}>≈ 5 sugar cubes</span>
      </div>
    </AbsoluteFill>
  );
};
