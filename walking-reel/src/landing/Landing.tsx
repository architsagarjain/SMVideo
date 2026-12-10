import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import plan from './plan.json';

/**
 * PeakX landing-page video (16:9), after the reference reel: two-tier word-by-word subtitles on her
 * chest (small white words, the key phrase big in PeakX green), hard-cut punch-ins, dark full-screen
 * graphics with 3D icons, stacking pills and bullet lists, photo cards in the space beside her, and a
 * client testimonial. Timeline: src/landing/plan.json (scripts/landing_plan.py), all in output seconds.
 *
 * Rendered as two transparent layers for the HDR export (scripts/landing_hdr.py): `gfx` (text, pills,
 * dark screens) and `media` (photos, 3D icons, the testimonial video), which get different HDR lifts.
 * `layer="all"` adds the SDR footage for previews.
 */
const TIGHT = 'Inter Tight';
loadFont({family: TIGHT, url: staticFile('fonts/InterTight.ttf'), weight: '100 900'});
const MONT = 'Montserrat';
loadFont({family: MONT, url: staticFile('fonts/montserrat-latin-900-normal.woff2'), weight: '900'});
loadFont({family: MONT, url: staticFile('fonts/montserrat-latin-800-normal.woff2'), weight: '800'});

// back = text that sits BEHIND her (composited under her matte in scripts/landing_hdr.py)
type Layer = 'all' | 'gfx' | 'media' | 'back';
const LayerCtx = createContext<Layer>('all');
// Style options (defaults = the delivered cut): cap 'tier' | 'box' | 'pop', bg 'dark' | 'blur' | 'grid'
type Opts = {cap: string; bg: string};
const OptCtx = createContext<Opts>({cap: 'tier', bg: 'grid'});
const FPS = plan.fps;
export const LANDING_FRAMES = plan.frames;
const S0 = plan.S0, G = plan.G;

const W = '#FFFFFF';
const INK = '#0E110F';
const G1 = '#3BE06A';
const G2 = '#13B13E';
const GREEN_TEXT: React.CSSProperties = {
  backgroundImage: 'linear-gradient(180deg, #B8FFCB 0%, #4BE77A 42%, #13B13E 100%)',
  WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
};
const GLOW = 'drop-shadow(0 0 22px rgba(46,214,96,0.35)) drop-shadow(0 6px 16px rgba(0,0,0,0.55))';
const SHADOW_TXT = '0 2px 14px rgba(0,0,0,0.65), 0 0 2px rgba(0,0,0,0.5)';

type Ev = {kind: string; a: number; b: number; hide: boolean; [k: string]: any};
const EVENTS = plan.events as Ev[];
const CAPS = plan.caps as {s: number; e: number; w: {t: string; at: number}[]; key: number[] | null; pos?: string}[];
const INK_TEXT = '#0D120E';
const GREEN_DEEP: React.CSSProperties = {
  backgroundImage: 'linear-gradient(180deg, #7CF5A0 0%, #2FD862 45%, #0E9C36 100%)',
  WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const vis = (t: number, a: number, b: number, fo = 0.22) => (t < a || t > b + fo ? 0 : 1 - tween(t, b, fo, EASE_IN));
const pop = (t: number, at: number, d = 0.32) => {
  // overshoot pop 0 -> 1.06 -> 1
  const p = clamp01((t - at) / d);
  if (p <= 0) return 0;
  return p < 0.65 ? lerp(EASE_OUT(p / 0.65), 0, 1.07) : lerp((p - 0.65) / 0.35, 1.07, 1);
};

// ------------------------------------------------------------------------------------------------
// Layer helpers: media (photos, 3D icons, video) and gfx (everything else) render separately
// ------------------------------------------------------------------------------------------------
const Media: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => {
  const layer = useContext(LayerCtx);
  return <div style={{...style, visibility: layer === 'gfx' ? 'hidden' : 'visible'}}>{children}</div>;
};
const Icon: React.FC<{name: string; size: number; style?: React.CSSProperties}> = ({name, size, style}) => (
  <Media style={{width: size, height: size, flex: 'none', ...style}}>
    <Img src={staticFile(`landing/emoji/${name}.png`)} style={{width: size, height: size, objectFit: 'contain', filter: 'drop-shadow(0 10px 18px rgba(0,0,0,0.35))'}} />
  </Media>
);
const Photo: React.FC<{img: string; w: number; h: number; pos?: string; radius?: number; border?: number}> = ({img, w, h, pos = '50% 50%', radius = 22, border = 8}) => (
  <Media style={{width: w + border * 2, height: h + border * 2, padding: border, background: W, borderRadius: radius + border, boxShadow: '0 30px 60px -24px rgba(0,0,0,0.6)'}}>
    <Img src={staticFile(`landing/img/${img}.jpg`)} style={{width: w, height: h, objectFit: 'cover', objectPosition: pos, borderRadius: radius, display: 'block'}} />
  </Media>
);

// ------------------------------------------------------------------------------------------------
// Subtitles: small white words, the key phrase big in green (two-tier, like the reference)
// ------------------------------------------------------------------------------------------------
// word entrance, as in the reference: fade up out of a blur
const wordIn = (t: number, at: number, d = 0.3) => tween(t, at - 0.05, d, EASE_OUT);
const SmallWord: React.FC<{t: number; at: number; text: string; size: number; color?: string; shadow?: boolean}> = ({t, at, text, size, color = W, shadow = true}) => {
  const p = wordIn(t, at);
  return (
    <span style={{fontFamily: TIGHT, fontWeight: 600, fontSize: size, color, lineHeight: 1.1, whiteSpace: 'nowrap', textShadow: shadow ? SHADOW_TXT : undefined, opacity: p,
      translate: `0 ${(1 - p) * 14}px`, filter: p < 1 ? `blur(${(1 - p) * 9}px)` : undefined, display: 'inline-block'}}>
      {text}
    </span>
  );
};
const KeyWord: React.FC<{t: number; at: number; text: string; size: number; deep?: boolean}> = ({t, at, text, size, deep}) => {
  const p = wordIn(t, at, 0.42);
  return (
    <span style={{fontFamily: MONT, fontWeight: 900, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 0.98, whiteSpace: 'nowrap', display: 'inline-block',
      ...(deep ? GREEN_DEEP : GREEN_TEXT), opacity: p, translate: `0 ${(1 - p) * size * 0.22}px`, scale: `${lerp(p, 1.1, 1)}`,
      filter: p < 1 ? `blur(${(1 - p) * 16}px) brightness(${lerp(p, 0.5, 1)})` : undefined}}>
      {text}
    </span>
  );
};

type Cap = (typeof CAPS)[number];
const capOut = (t: number, c: Cap) => 1 - tween(t, c.e - 0.12, 0.12, EASE_IN);

// chest block: a small line spread across the width of the big key line, the rest tucked under it on the right
const ChestCaption: React.FC<{t: number; c: Cap; dark: boolean}> = ({t, c, dark}) => {
  const k = c.key;
  const pre = k ? c.w.slice(0, k[0]) : c.w;
  const key = k ? c.w.slice(k[0], k[1]) : [];
  const post = k ? c.w.slice(k[1]) : [];
  const keyText = key.map((w) => w.t).join(' ');
  const size = Math.min(124, 1180 / Math.max(5, keyText.length * 0.72));
  const smallSize = key.length ? 48 : 54;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: dark ? 800 : key.length ? 735 : 790, display: 'flex', justifyContent: 'center', opacity: capOut(t, c)}}>
      <div style={{display: 'inline-flex', flexDirection: 'column', alignItems: 'stretch', maxWidth: 1500}}>
        {pre.length ? (
          <div style={{display: 'flex', justifyContent: key.length && pre.length > 1 ? 'space-between' : key.length ? 'flex-start' : 'center', columnGap: 22, paddingLeft: key.length ? size * 0.06 : 0, paddingRight: key.length ? size * 0.06 : 0}}>
            {pre.map((w, i) => <SmallWord key={i} t={t} at={w.at} text={w.t} size={smallSize} />)}
          </div>
        ) : null}
        {key.length ? (
          <div style={{display: 'flex', justifyContent: 'center', columnGap: size * 0.26, filter: GLOW, marginTop: -2}}>
            {key.map((w, i) => <KeyWord key={i} t={t} at={w.at} text={w.t} size={size} />)}
          </div>
        ) : null}
        {post.length ? (
          <div style={{display: 'flex', justifyContent: key.length ? 'flex-end' : 'center', columnGap: 16, marginTop: 2, paddingRight: size * 0.06}}>
            {post.map((w, i) => <SmallWord key={i} t={t} at={w.at} text={w.t} size={key.length ? 42 : smallSize} />)}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// depth block: the key word huge across the top of the frame, behind her head; small words in dark ink on the wall
const DepthCaption: React.FC<{t: number; c: Cap}> = ({t, c}) => {
  const k = c.key as number[];
  const pre = c.w.slice(0, k[0]);
  const key = c.w.slice(k[0], k[1]);
  const post = c.w.slice(k[1]);
  const keyText = key.map((w) => w.t).join(' ');
  const size = Math.min(215, 1500 / Math.max(5, keyText.length * 0.7));
  // a short key word leaves its tail words on her hair: put them beside the word instead of under it
  const narrow = size * 0.68 * keyText.length < 1000;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 8, display: 'flex', justifyContent: 'center', opacity: capOut(t, c)}}>
      <div style={{display: 'inline-flex', flexDirection: 'column', alignItems: 'stretch'}}>
        <div style={{display: 'flex', justifyContent: 'flex-start', columnGap: 16, paddingLeft: size * 0.06, height: 52}}>
          {pre.map((w, i) => <SmallWord key={i} t={t} at={w.at} text={w.t} size={44} color={INK_TEXT} shadow={false} />)}
        </div>
        <div style={{display: 'flex', alignItems: 'flex-end', columnGap: 18, marginTop: -size * 0.12}}>
          <div style={{display: 'flex', columnGap: size * 0.24, filter: 'drop-shadow(0 10px 22px rgba(0,0,0,0.28))'}}>
            {key.map((w, i) => <KeyWord key={i} t={t} at={w.at} text={w.t} size={size} deep />)}
          </div>
          {narrow ? (
            <div style={{display: 'flex', columnGap: 14, marginBottom: size * 0.2}}>
              {post.map((w, i) => <SmallWord key={i} t={t} at={w.at} text={w.t} size={44} color={INK_TEXT} shadow={false} />)}
            </div>
          ) : null}
        </div>
        {!narrow ? (
          <div style={{display: 'flex', justifyContent: 'flex-end', columnGap: 14, marginTop: -size * 0.1, paddingRight: size * 0.04}}>
            {post.map((w, i) => <SmallWord key={i} t={t} at={w.at} text={w.t} size={44} color={INK_TEXT} shadow={false} />)}
          </div>
        ) : null}
      </div>
    </div>
  );
};

const Captions: React.FC<{t: number; dark: boolean}> = ({t, dark}) => {
  const layer = useContext(LayerCtx);
  const c = CAPS.find((x) => t >= x.s && t < x.e);
  if (!c) return null;
  if (c.pos === 'depth' && !dark) return layer === 'gfx' || layer === 'media' ? null : <DepthCaption t={t} c={c} />;
  if (layer === 'back') return null;
  return <ChestCaption t={t} c={c} dark={dark} />;
};

// ------------------------------------------------------------------------------------------------
// Building blocks
// ------------------------------------------------------------------------------------------------
const Dark: React.FC<{t: number; a: number; children?: React.ReactNode}> = ({t, a, children}) => {
  const k = tween(t, a, 0.5, EASE_OUT);
  const {bg} = useContext(OptCtx);
  if (bg === 'blur')
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{filter: 'blur(38px) brightness(0.42) saturate(0.7)', scale: '1.12'}}><Footage t={t} /></AbsoluteFill>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 80% at 50% 45%, rgba(10,40,22,0.35), rgba(0,0,0,0.55))'}} />
        <AbsoluteFill style={{scale: `${lerp(k, 1.035, 1)}`}}>{children}</AbsoluteFill>
      </AbsoluteFill>
    );
  if (bg === 'grid')
    return (
      <AbsoluteFill style={{background: '#030806'}}>
        <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(59,224,106,0.09) 2px, transparent 2px), linear-gradient(90deg, rgba(59,224,106,0.09) 2px, transparent 2px)',
          backgroundSize: '96px 96px', backgroundPosition: `0 ${-t * 14}px`, maskImage: 'radial-gradient(ellipse 75% 70% at 50% 45%, #000 20%, transparent 85%)'}} />
        <AbsoluteFill style={{background: 'radial-gradient(circle 620px at 50% 40%, rgba(59,224,106,0.16), rgba(0,0,0,0))', scale: `${lerp(k, 1.15, 1)}`}} />
        <AbsoluteFill style={{scale: `${lerp(k, 1.035, 1)}`}}>{children}</AbsoluteFill>
      </AbsoluteFill>
    );
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 80% at 50% 42%, #10241A 0%, #08120C 48%, #020403 100%)'}}>
      <AbsoluteFill style={{background: 'radial-gradient(circle 520px at 50% 38%, rgba(59,224,106,0.10), rgba(0,0,0,0))', scale: `${lerp(k, 1.15, 1)}`}} />
      <AbsoluteFill style={{scale: `${lerp(k, 1.035, 1)}`}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

// 3D object entrance (the reference swings its 3D props in): spin in from the side out of depth, then float
const Enter3D: React.FC<{t: number; at: number; from?: 'left' | 'right'; children: React.ReactNode; float?: number}> = ({t, at, from = 'left', children, float = 1}) => {
  const p = tween(t, at - 0.05, 0.7, EASE_OUT);
  const dir = from === 'left' ? -1 : 1;
  const idle = t - at;
  return (
    <div style={{perspective: 1400}}>
      <div style={{opacity: Math.min(1, p * 1.6), transform: `translateX(${dir * (1 - p) * 320}px) translateY(${Math.sin(idle * 1.8) * 10 * float}px) rotateY(${dir * (1 - p) * -80 + Math.sin(idle * 1.2) * 6 * float}deg) rotateZ(${dir * (1 - p) * 18 + Math.sin(idle * 1.5) * 2 * float}deg) scale(${lerp(p, 0.6, 1)})`,
        filter: p < 1 ? `blur(${(1 - p) * 10}px)` : undefined}}>
        {children}
      </div>
    </div>
  );
};

const Pill: React.FC<{t: number; at: number; icon?: string; text: string; size?: number; green?: boolean; cross?: boolean}> = ({t, at, icon, text, size = 40, green, cross}) => {
  const p = pop(t, at);
  if (p <= 0) return null;
  return (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.4, padding: `${size * 0.28}px ${size * 0.75}px ${size * 0.3}px ${icon ? size * 0.36 : size * 0.75}px`, borderRadius: 999,
      background: green ? `linear-gradient(180deg, ${G1}, ${G2})` : 'rgba(255,255,255,0.96)', border: green ? 'none' : '2px solid rgba(255,255,255,0.6)',
      boxShadow: '0 18px 36px -16px rgba(0,0,0,0.6)', scale: `${p}`, opacity: Math.min(1, p * 2), transformOrigin: '20% 50%'}}>
      {icon ? (
        <div style={{position: 'relative'}}>
          <Icon name={icon} size={size * 1.45} />
          {cross ? <Icon name="cross" size={size * 0.8} style={{position: 'absolute', right: -size * 0.25, bottom: -size * 0.15}} /> : null}
        </div>
      ) : null}
      <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: size, color: green ? W : INK_TEXT, letterSpacing: -0.5, whiteSpace: 'nowrap'}}>{text}</span>
    </div>
  );
};

const Block: React.FC<{t: number; at: number; name: string; role: string; size?: number; align?: 'flex-start' | 'flex-end' | 'center'}> = ({t, at, name, role, size = 64, align = 'flex-start'}) => {
  const p = tween(t, at, 0.4, EASE_OUT);
  const p2 = tween(t, at + 0.12, 0.4, EASE_OUT);
  const sh = '0 16px 34px -14px rgba(0,0,0,0.55)';
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: align, gap: 8}}>
      <div style={{background: `linear-gradient(180deg, ${G1}, ${G2})`, color: W, fontFamily: TIGHT, fontWeight: 850, fontSize: size, lineHeight: 1, whiteSpace: 'nowrap', padding: `${size * 0.16}px ${size * 0.34}px ${size * 0.22}px`, borderRadius: 14, boxShadow: sh, clipPath: `inset(0 ${(1 - p) * 100}% 0 0 round 14px)`}}>{name}</div>
      {role ? (
        <div style={{background: INK, color: W, fontFamily: TIGHT, fontWeight: 600, fontSize: size * 0.56, lineHeight: 1, whiteSpace: 'nowrap', padding: `${size * 0.16}px ${size * 0.28}px ${size * 0.19}px`, borderRadius: 11, boxShadow: sh, clipPath: `inset(0 ${(1 - p2) * 100}% 0 0 round 11px)`}}>{role}</div>
      ) : null}
    </div>
  );
};

const BigGreen: React.FC<{t: number; at: number; text: string; size: number}> = ({t, at, text, size}) => {
  const p = tween(t, at - 0.03, 0.34, EASE_OUT);
  return (
    <div style={{filter: GLOW, opacity: p, scale: `${lerp(p, 1.25, 1)}`}}>
      <div style={{fontFamily: MONT, fontWeight: 900, fontSize: size * 0.9, letterSpacing: -size * 0.035, lineHeight: 1, ...GREEN_TEXT, filter: p < 1 ? `blur(${(1 - p) * 14}px)` : undefined, whiteSpace: 'nowrap'}}>{text}</div>
    </div>
  );
};
const SmallText: React.FC<{t: number; at: number; text: string; size?: number; color?: string}> = ({t, at, text, size = 50, color = W}) => {
  const p = tween(t, at - 0.03, 0.25, EASE_OUT);
  return <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: size, color, opacity: p, translate: `0 ${(1 - p) * 12}px`, letterSpacing: -0.4, textShadow: SHADOW_TXT}}>{text}</div>;
};

const sideX = (side: string, w: number) => (side === 'left' ? 70 : 1920 - 70 - w);

// ------------------------------------------------------------------------------------------------
// Event components
// ------------------------------------------------------------------------------------------------
const NameTag: React.FC<{t: number; e: Ev}> = ({t, e}) => (
  <div style={{position: 'absolute', left: 120, top: 420, opacity: vis(t, e.a, e.b)}}>
    <Block t={t} at={e.a} name={e.name} role={e.role} size={68} />
  </div>
);

const Chips: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  const grid = !!e.grid;
  const w = grid ? 620 : 600;
  const n = e.items.length;
  const top = grid ? 330 : Math.max(330, 520 - n * 55) - (e.title ? 40 : 0);
  return (
    <div style={{position: 'absolute', left: sideX(e.side, w), top, width: w, opacity: o, display: 'flex', flexDirection: 'column', alignItems: e.side === 'left' ? 'flex-start' : 'flex-end', gap: 18}}>
      {e.title ? <Block t={t} at={e.a} name={e.title} role="" size={36} align={e.side === 'left' ? 'flex-start' : 'flex-end'} /> : null}
      <div style={{display: 'flex', flexWrap: 'wrap', flexDirection: grid ? 'row' : 'column', justifyContent: e.side === 'left' ? 'flex-start' : 'flex-end', alignItems: e.side === 'left' ? 'flex-start' : 'flex-end', gap: grid ? 16 : 18}}>
        {e.items.map((it: any, i: number) => (
          <Pill key={i} t={t} at={it.at} icon={it.icon} text={it.text} size={grid ? 34 : 38} cross={it.cross} />
        ))}
      </div>
    </div>
  );
};

const Stats: React.FC<{t: number; e: Ev}> = ({t, e}) => (
  <Dark t={t} a={e.a}>
    <div style={{position: 'absolute', left: 0, right: 0, top: 230, display: 'flex', justifyContent: 'center', gap: 220}}>
      {e.items.map((it: any, i: number) => {
        const p = pop(t, it.at - 0.15);
        const c = tween(t, it.at, 1.1, EASE_OUT);
        const n = it.to >= 10 ? Math.round(lerp(c, it.from, it.to)) : it.to;
        return (
          <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: Math.min(1, p * 2), scale: `${Math.max(0.01, p)}`}}>
            <Enter3D t={t} at={it.at - 0.15} from={i ? 'right' : 'left'}><Icon name={it.icon} size={190} /></Enter3D>
            <BigGreen t={t} at={it.at} text={`${n}${it.suffix}`} size={150} />
            <SmallText t={t} at={it.at + 0.2} text={it.label} size={44} color="rgba(255,255,255,0.85)" />
          </div>
        );
      })}
    </div>
  </Dark>
);

const Bullets: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const on = e.items.filter((it: any) => t >= it.at - 0.05);
  const cur = on.length ? on[on.length - 1] : null;
  const curI = on.length - 1;
  const top = 540 - (e.items.length * 104 + 90) / 2;
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 170, top, display: 'flex', flexDirection: 'column', gap: 30}}>
        <div style={{display: 'flex', columnGap: 14}}>
          {e.title.split(' ').map((w: string, i: number) => <SmallWord key={i} t={t} at={e.a + 0.1 + i * 0.07} text={w} size={44} color="rgba(255,255,255,0.62)" shadow={false} />)}
        </div>
        {e.items.map((it: any, i: number) => {
          const d = tween(t, it.at - 0.05, 0.25, EASE_OUT);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 30}}>
              <div style={{width: 18, height: 18, borderRadius: 99, background: G1, boxShadow: `0 0 18px ${G1}`, scale: `${d}`, flex: 'none'}} />
              <div style={{display: 'flex', columnGap: 18, flexWrap: 'wrap', maxWidth: 1000}}>
                {it.text.split(' ').map((w: string, j: number) => (
                  <span key={j} style={{display: 'inline-block'}}>
                    <SmallWord t={t} at={it.at + j * 0.08} text={w} size={64} shadow={false} />
                  </span>
                ))}
              </div>
            </div>
          );
        })}
      </div>
      {cur ? (
        <div key={curI} style={{position: 'absolute', left: 1330, top: 330}}>
          <Enter3D t={t} at={cur.at - 0.05} from="right">
            <Icon name={cur.icon} size={380} />
          </Enter3D>
        </div>
      ) : null}
    </Dark>
  );
};

const PhotoSide: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  const p = pop(t, e.a);
  const w = 440, h = 500;
  const other = e.side === 'right' ? 'left' : 'right';
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: sideX(e.side, w + 16), top: 90, scale: `${Math.max(0.01, p)}`, transformOrigin: '50% 60%'}}>
        <Photo img={e.img} w={w} h={h} pos="50% 30%" />
        <div style={{position: 'absolute', left: -20, top: h + 18}}>
          <Block t={t} at={e.a + 0.25} name={e.tag} role={e.role} size={50} />
        </div>
      </div>
      <div style={{position: 'absolute', left: sideX(other, 620), top: 330, width: 620, display: 'flex', flexDirection: 'column', gap: 18, alignItems: other === 'left' ? 'flex-start' : 'flex-end'}}>
        {e.pills.map((it: any, i: number) => (
          <Pill key={i} t={t} at={it.at} icon={it.icon} text={it.text} size={38} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

const KgStat: React.FC<{t: number; e: Ev; x: number}> = ({t, e, x}) => {
  const c = tween(t, e.at1, 0.9, EASE_OUT);
  const kg = t < e.at1 ? e.w0 : Math.round(lerp(c, e.w0, e.w1));
  const p0 = pop(t, e.at0);
  return (
    <div style={{position: 'absolute', left: x, top: 230, display: 'flex', flexDirection: 'column', gap: 14}}>
      {e.who ? <SmallText t={t} at={e.a + 0.1} text={e.who} size={40} color="rgba(255,255,255,0.65)" /> : null}
      <div style={{display: 'flex', alignItems: 'baseline', gap: 22, opacity: Math.min(1, p0 * 2), scale: `${Math.max(0.01, p0)}`, transformOrigin: '0 50%'}}>
        <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 80, color: 'rgba(255,255,255,0.55)', textDecoration: t > e.at1 ? 'line-through' : 'none', textDecorationThickness: 6}}>{e.w0} kg</span>
        <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 64, color: G1, opacity: t > e.at1 - 0.2 ? 1 : 0}}>→</span>
      </div>
      {t > e.at1 - 0.05 ? <BigGreen t={t} at={e.at1} text={`${kg} kg`} size={190} /> : <div style={{height: 190}} />}
      <SmallText t={t} at={e.noteAt} text={e.note} size={48} />
    </div>
  );
};

const BA: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const p1 = pop(t, e.a + 0.05), p2 = pop(t, e.a + 0.3);
  const lab = (txt: string, green: boolean, p: number) => (
    <div style={{position: 'absolute', left: 22, top: 22, padding: '8px 20px 10px', borderRadius: 999, background: green ? G2 : 'rgba(10,14,11,0.85)', color: W, fontFamily: TIGHT, fontWeight: 800, fontSize: 34, opacity: p}}>{txt}</div>
  );
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 210, top: 120, display: 'flex', gap: 26}}>
        <div style={{position: 'relative', scale: `${Math.max(0.01, p1)}`}}>
          <Photo img={e.before} w={380} h={760} pos="50% 50%" radius={18} border={6} />
          <Media>{lab('Before', false, Math.min(1, p1))}</Media>
        </div>
        <div style={{position: 'relative', scale: `${Math.max(0.01, p2)}`}}>
          <Photo img={e.after} w={380} h={760} pos="50% 50%" radius={18} border={6} />
          <Media>{lab('After', true, Math.min(1, p2))}</Media>
        </div>
      </div>
      <KgStat t={t} e={e} x={1110} />
    </Dark>
  );
};

const Client2: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const p = pop(t, e.a + 0.05);
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 230, top: 170, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 26}}>
        <div style={{scale: `${Math.max(0.01, p)}`}}>
          <Icon name="woman" size={240} />
        </div>
        <Block t={t} at={e.a + 0.15} name="Client 2" role="" size={56} />
        {e.items.map((it: any, i: number) => (
          <Pill key={i} t={t} at={it.at} icon={it.icon} text={it.text} size={42} />
        ))}
      </div>
      <KgStat t={t} e={e} x={1080} />
    </Dark>
  );
};

const TestimonialCut: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const p = pop(t, e.a + 0.05);
  const layer = useContext(LayerCtx);
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 300, top: 90, scale: `${Math.max(0.01, p)}`}}>
        <Media style={{width: 640, height: 640, borderRadius: 30, overflow: 'hidden', border: '8px solid #fff', boxShadow: '0 40px 80px -30px rgba(0,0,0,0.8)', position: 'relative', background: '#000'}}>
          {layer !== 'gfx'
            ? e.segs.map((s: any, i: number) => {
                const start = i === 0 ? e.a : s.at; // first clip shows from the cut, slightly before its audio
                return (
                  <Sequence key={i} from={Math.round(start * FPS)} durationInFrames={Math.round((i + 1 < e.segs.length ? e.segs[i + 1].at - start : e.b + 0.3 - start) * FPS)} layout="none">
                    <OffthreadVideo src={staticFile('landing/testimonial.mp4')} startFrom={Math.round((s.from - (s.at - start)) * FPS)} muted style={{width: 624, height: 624, objectFit: 'cover'}} />
                  </Sequence>
                );
              })
            : null}
          <div style={{position: 'absolute', left: 20, top: 20, display: 'flex', alignItems: 'center', gap: 10, padding: '8px 18px', borderRadius: 999, background: '#E5342E', color: W, fontFamily: TIGHT, fontWeight: 800, fontSize: 26}}>
            <div style={{width: 12, height: 12, borderRadius: 99, background: W, opacity: Math.floor(t * 1.6) % 2 ? 0.4 : 1}} />
            LIVE CALL
          </div>
        </Media>
      </div>
      <div style={{position: 'absolute', left: 1030, top: 230, display: 'flex', flexDirection: 'column', gap: 18}}>
        <div style={{display: 'flex', gap: 8}}>
          {[0, 1, 2, 3, 4].map((i) => (
            <div key={i} style={{scale: `${Math.max(0.01, pop(t, e.a + 0.25 + i * 0.08))}`}}>
              <Icon name="star" size={66} />
            </div>
          ))}
        </div>
        <SmallText t={t} at={e.a + 0.4} text="Real client," size={70} />
        <BigGreen t={t} at={e.a + 0.6} text="real call" size={120} />
      </div>
    </Dark>
  );
};

const Price: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const p = pop(t, e.a + 0.05);
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, bottom: 60, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 60}}>
        <Enter3D t={t} at={e.a + 0.05}><Icon name="phone" size={320} /></Enter3D>
        <div style={{display: 'flex', flexDirection: 'column', gap: 6}}>
          <SmallText t={t} at={e.at} text={e.small} size={56} />
          {t > e.priceAt - 0.05 ? <BigGreen t={t} at={e.priceAt} text="₹99" size={330} /> : <div style={{height: 330}} />}
        </div>
      </div>
    </Dark>
  );
};

const Hero: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const p = pop(t, e.a + 0.05);
  const fl = Math.sin(t * 2) * 8;
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, bottom: 60, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 70}}>
        <div style={{position: 'relative'}}>
          <Enter3D t={t} at={e.a + 0.05}><Icon name={e.icon} size={e.photo ? 240 : 320} /></Enter3D>
          {e.cross ? (
            <div style={{position: 'absolute', right: -20, bottom: -10, scale: `${Math.max(0.01, pop(t, e.bigAt))}`}}>
              <Icon name="cross" size={130} />
            </div>
          ) : null}
        </div>
        <div style={{display: 'flex', flexDirection: 'column', gap: 4, maxWidth: e.photo ? 760 : 1100}}>
          <SmallText t={t} at={e.smallAt} text={e.small} size={56} />
          {t > e.bigAt - 0.05 ? <BigGreen t={t} at={e.bigAt} text={e.big} size={Math.min(200, (e.photo ? 740 : 1080) / (e.big.length * 0.56))} /> : <div style={{height: Math.min(200, (e.photo ? 740 : 1080) / (e.big.length * 0.56))}} />}
          {e.sub ? <SmallText t={t} at={e.subAt} text={e.sub} size={52} /> : null}
        </div>
        {e.photo ? (
          <div style={{scale: `${Math.max(0.01, pop(t, e.subAt + 0.1))}`}}>
            <Photo img={e.photo} w={420} h={560} pos="50% 30%" />
          </div>
        ) : null}
      </div>
    </Dark>
  );
};

const Steps: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  const n = e.items.length;
  const lastOn = e.items.filter((it: any) => t >= it.at).length;
  return (
    <div style={{position: 'absolute', left: sideX(e.side, 560), top: 210, width: 560, opacity: o}}>
      <div style={{position: 'absolute', left: 52, top: 60, width: 6, borderRadius: 3, background: 'rgba(10,14,11,0.5)', height: (n - 1) * 140}} />
      <div style={{position: 'absolute', left: 52, top: 60, width: 6, borderRadius: 3, background: G1, height: Math.max(0, lastOn - 1) * 140 * tween(t, e.items[Math.max(0, lastOn - 1)].at, 0.4), boxShadow: `0 0 14px ${G1}`}} />
      {e.items.map((it: any, i: number) => {
        const p = pop(t, it.at);
        return (
          <div key={i} style={{position: 'absolute', left: 0, top: i * 140, display: 'flex', alignItems: 'center', gap: 22, opacity: Math.min(1, p * 2)}}>
            <div style={{width: 116, height: 116, borderRadius: 99, background: 'rgba(10,14,11,0.9)', border: `3px solid ${G1}`, display: 'flex', alignItems: 'center', justifyContent: 'center', scale: `${Math.max(0.01, p)}`, boxShadow: '0 16px 30px -12px rgba(0,0,0,0.6)'}}>
              <Icon name={it.icon} size={70} />
            </div>
            <div style={{padding: '12px 24px 14px', borderRadius: 14, background: 'rgba(10,14,11,0.9)', fontFamily: TIGHT, fontWeight: 750, fontSize: 40, color: W, whiteSpace: 'nowrap', boxShadow: '0 16px 30px -12px rgba(0,0,0,0.6)'}}>{it.text}</div>
          </div>
        );
      })}
    </div>
  );
};

const Certs: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const rows = [e.items.slice(0, 3), e.items.slice(3)];
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 70, display: 'flex', justifyContent: 'center'}}>
        <SmallText t={t} at={e.a + 0.05} text={e.title} size={46} color="rgba(255,255,255,0.75)" />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 160, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30}}>
        {rows.map((r: any[], ri: number) => (
          <div key={ri} style={{display: 'flex', gap: 30}}>
            {r.map((it: any, i: number) => {
              const p = pop(t, it.at);
              return (
                <div key={i} style={{scale: `${Math.max(0.01, p)}`, opacity: Math.min(1, p * 2)}}>
                  <Photo img={it.img} w={500} h={352} radius={10} border={6} />
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </Dark>
  );
};

const Feature: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  const p = pop(t, e.a);
  return (
    <div style={{position: 'absolute', left: sideX(e.side, 480), top: 70, opacity: o, scale: `${Math.max(0.01, p)}`, transformOrigin: '50% 60%'}}>
      <Photo img={e.img} w={460} h={500} pos="50% 40%" />
      <div style={{position: 'absolute', left: -14, top: 518}}>
        <Block t={t} at={e.a + 0.25} name={e.line1} role={e.line2} size={50} />
      </div>
    </div>
  );
};

const Foods: React.FC<{t: number; e: Ev}> = ({t, e}) => (
  <Dark t={t} a={e.a}>
    <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center'}}>
      <BigGreen t={t} at={e.a + 0.1} text={e.title} size={110} />
    </div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center', gap: 150}}>
      {e.items.map((it: any, i: number) => {
        const p = pop(t, it.at);
        return (
          <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20, width: 380, opacity: Math.min(1, p * 2)}}>
            <div style={{position: 'relative'}}>
              <Enter3D t={t} at={it.at} from={i === 2 ? 'right' : 'left'}><Icon name={it.icon} size={230} /></Enter3D>
              <div style={{position: 'absolute', right: -10, bottom: 0, scale: `${Math.max(0.01, pop(t, it.at + 0.2))}`}}>
                <Icon name="check" size={90} />
              </div>
            </div>
            <div style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 46, color: W, textAlign: 'center', lineHeight: 1.1}}>{it.text}</div>
          </div>
        );
      })}
    </div>
  </Dark>
);

const Chats: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  return (
    <div style={{position: 'absolute', left: sideX(e.side, 560), top: 70, width: 560, height: 900, opacity: o}}>
      <div style={{position: 'absolute', left: 0, top: 0}}>
        <Pill t={t} at={e.a} icon={e.pill.icon} text={e.pill.text} size={40} green />
      </div>
      {e.items.map((it: any, i: number) => {
        const p = pop(t, it.at);
        return (
          <div key={i} style={{position: 'absolute', left: 10 + i * 34, top: 130 + i * 120, scale: `${Math.max(0.01, p)}`, opacity: Math.min(1, p * 2), transformOrigin: '30% 30%'}}>
            <Media style={{width: 480, borderRadius: 22, overflow: 'hidden', border: '5px solid #fff', boxShadow: '0 30px 60px -24px rgba(0,0,0,0.7)', background: '#0B141A'}}>
              <Img src={staticFile(`landing/img/${it.img}.jpg`)} style={{width: '100%', display: 'block', maxHeight: 520, objectFit: 'cover', objectPosition: '50% 0%'}} />
            </Media>
          </div>
        );
      })}
    </div>
  );
};

const Offer: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  const p = pop(t, e.at);
  return (
    <div style={{position: 'absolute', left: sideX(e.side, 520), top: 250, width: 520, opacity: o * Math.min(1, p * 2), scale: `${Math.max(0.01, p)}`}}>
      <div style={{background: 'rgba(10,14,11,0.92)', border: `2px solid rgba(110,240,150,0.35)`, borderRadius: 34, padding: '34px 40px', boxShadow: '0 30px 60px -24px rgba(0,0,0,0.7)', display: 'flex', flexDirection: 'column', gap: 6}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 20}}>
          <Icon name="phone" size={96} />
          <div style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 42, color: W, lineHeight: 1.1}}>One-on-one<br />call with me</div>
        </div>
        {t > e.priceAt - 0.05 ? <BigGreen t={t} at={e.priceAt} text="₹99" size={200} /> : <div style={{height: 200}} />}
      </div>
    </div>
  );
};

const Button: React.FC<{t: number; at: number; text: string; size?: number}> = ({t, at, text, size = 54}) => {
  const p = pop(t, at, 0.4);
  const pulse = 1 + Math.max(0, Math.sin((t - at) * 5)) * 0.03;
  return (
    <div style={{scale: `${Math.max(0.01, p) * pulse}`, display: 'inline-flex', padding: `${size * 0.42}px ${size * 1.1}px ${size * 0.46}px`, borderRadius: 999, background: `linear-gradient(180deg, #5BEA85, ${G2})`, boxShadow: `0 0 40px rgba(59,224,106,0.45), 0 20px 40px -16px rgba(0,0,0,0.6)`, fontFamily: TIGHT, fontWeight: 850, fontSize: size, color: W, letterSpacing: -0.5, whiteSpace: 'nowrap'}}>
      {text}
    </div>
  );
};

const CTA: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: sideX('right', 560), top: 260, width: 560, display: 'flex', flexDirection: 'column', gap: 22, alignItems: 'flex-end'}}>
        {e.steps.map((s: any, i: number) => {
          const p = pop(t, s.at);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 18, scale: `${Math.max(0.01, p)}`, opacity: Math.min(1, p * 2), transformOrigin: '100% 50%'}}>
              <div style={{padding: '12px 24px 14px', borderRadius: 14, background: 'rgba(10,14,11,0.9)', fontFamily: TIGHT, fontWeight: 750, fontSize: 40, color: W, whiteSpace: 'nowrap'}}>{s.text}</div>
              <div style={{width: 74, height: 74, borderRadius: 99, background: `linear-gradient(180deg, ${G1}, ${G2})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: TIGHT, fontWeight: 900, fontSize: 40, color: W}}>{i + 1}</div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 870, display: 'flex', justifyContent: 'center'}}>
        <Button t={t} at={e.steps[0].at} text="Book your ₹99 call" size={56} />
      </div>
      <div style={{position: 'absolute', left: 1240, top: 720 + Math.abs(Math.sin(t * 4)) * 18, scale: `${Math.max(0.01, pop(t, e.steps[0].at + 0.2))}`}}>
        <Icon name="pointdown" size={140} />
      </div>
    </AbsoluteFill>
  );
};

const EndCard: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const k = tween(t, e.a, 0.5, EASE_OUT);
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 170, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26}}>
        <div style={{fontFamily: TIGHT, fontWeight: 900, fontSize: 210, letterSpacing: -9, color: W, opacity: k, scale: `${lerp(k, 1.2, 1)}`, filter: k < 1 ? `blur(${(1 - k) * 12}px)` : undefined, lineHeight: 1}}>
          Peak<span style={{...GREEN_TEXT}}>X</span>
        </div>
        <SmallText t={t} at={e.a + 0.25} text="Fitness that works around your life" size={54} color="rgba(255,255,255,0.85)" />
        <div style={{display: 'flex', gap: 18, marginTop: 20}}>
          <Pill t={t} at={e.a + 0.45} icon="phone" text="₹99 one-on-one call" size={36} />
          <Pill t={t} at={e.a + 0.6} icon="calendar" text="30 days free planner" size={36} />
          <Pill t={t} at={e.a + 0.75} icon="book" text="Women's Shredding Guide" size={36} />
        </div>
        <div style={{marginTop: 34}}>
          <Button t={t} at={e.a + 1.0} text="Book your call below" size={54} />
        </div>
      </div>
    </Dark>
  );
};

const Clip: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const layer = useContext(LayerCtx);
  const k = tween(t, e.a, e.b - e.a, (x: number) => x);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Media style={{position: 'absolute', inset: 0, scale: `${lerp(k, 1.0, 1.08)}`}}>
        {layer !== 'gfx' ? (
          <Sequence from={Math.round(e.a * FPS)} durationInFrames={Math.round((e.b - e.a + 0.4) * FPS)} layout="none">
            <OffthreadVideo src={staticFile(`landing/${e.src}`)} muted style={{width: 1920, height: 1080, objectFit: 'cover'}} />
          </Sequence>
        ) : null}
      </Media>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 45%, rgba(0,0,0,0.62) 100%)'}} />
      <div style={{position: 'absolute', right: 34, bottom: 22, fontFamily: TIGHT, fontWeight: 500, fontSize: 20, color: 'rgba(255,255,255,0.55)'}}>{e.credit}</div>
    </AbsoluteFill>
  );
};

const COMPONENTS: Record<string, React.FC<{t: number; e: Ev}>> = {
  nametag: NameTag, chips: Chips, stats: Stats, bullets: Bullets, photo: PhotoSide, ba: BA, client2: Client2,
  testimonial: TestimonialCut, price: Price, hero: Hero, steps: Steps, certs: Certs, feature: Feature, foods: Foods,
  chats: Chats, offer: Offer, cta: CTA, endcard: EndCard, clip: Clip,
};
const FULLSCREEN = ['stats', 'bullets', 'ba', 'client2', 'testimonial', 'price', 'hero', 'certs', 'foods', 'endcard', 'clip'];

// ------------------------------------------------------------------------------------------------
// SDR preview footage (the HDR export composites the original HLG takes instead)
// ------------------------------------------------------------------------------------------------
const zoomAt = (t: number) => (plan.zoom.find((z) => t >= z.a && t < z.b) ?? {s: 1}).s;
const Footage: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{scale: `${zoomAt(t)}`, transformOrigin: `${plan.origin[0]}px ${plan.origin[1]}px`}}>
    <Sequence durationInFrames={Math.round(S0 * FPS)} layout="none">
      <OffthreadVideo src={staticFile('landing/footage_1080.mp4')} muted style={{width: 1920, height: 1080}} />
    </Sequence>
    <Sequence from={Math.round((S0 + G) * FPS)} layout="none">
      <OffthreadVideo src={staticFile('landing/footage_1080.mp4')} startFrom={Math.round(S0 * FPS)} muted style={{width: 1920, height: 1080}} />
    </Sequence>
  </AbsoluteFill>
);

export const Landing: React.FC<{layer?: Layer; cap?: string; bg?: string}> = ({layer = 'all', cap = 'tier', bg = 'grid'}) => {
  const t = useCurrentFrame() / FPS;
  const active = EVENTS.filter((e) => t >= e.a && t <= e.b + 0.3);
  const full = active.find((e) => FULLSCREEN.includes(e.kind) && t >= e.a && t < e.b);
  const hide = active.some((e) => e.hide && t >= e.a && t < e.b);
  return (
    <LayerCtx.Provider value={layer}>
     <OptCtx.Provider value={{cap, bg}}>
      <AbsoluteFill style={{backgroundColor: layer === 'all' ? '#000' : 'transparent', visibility: layer === 'media' ? 'hidden' : 'visible'}}>
        {layer === 'all' ? <Footage t={t} /> : null}
        {layer === 'back' ? (!hide && !full ? <Captions t={t} dark={false} /> : null) : <>
        {active
          .filter((e) => !FULLSCREEN.includes(e.kind) && !full)
          .map((e, i) => {
            const C = COMPONENTS[e.kind];
            return <C key={i} t={t} e={e} />;
          })}
        {full ? React.createElement(COMPONENTS[full.kind], {t, e: full}) : null}
        {!hide ? <Captions t={t} dark={!!full} /> : null}
        </>}
      </AbsoluteFill>
     </OptCtx.Provider>
    </LayerCtx.Provider>
  );
};
