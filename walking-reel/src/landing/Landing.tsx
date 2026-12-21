import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {EASE_IN, EASE_IN_OUT, EASE_OUT, lerp, tween} from '../theme';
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
type Opts = {cap: string; bg: string; o?: Record<string, string>};
const OptCtx = createContext<Opts>({cap: 'tier', bg: 'grid'});
const useO = () => useContext(OptCtx).o ?? {};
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
const ChestCaption: React.FC<{t: number; c: Cap; dark: boolean; left?: boolean}> = ({t, c, dark, left}) => {
  const k = c.key;
  const pre = k ? c.w.slice(0, k[0]) : c.w;
  const key = k ? c.w.slice(k[0], k[1]) : [];
  const post = k ? c.w.slice(k[1]) : [];
  const keyText = key.map((w) => w.t).join(' ');
  const size = Math.min(left ? 96 : 124, (left ? 820 : 1180) / Math.max(5, keyText.length * 0.72));
  const smallSize = key.length ? 48 : 54;
  return (
    <div style={{position: 'absolute', left: left ? 120 : 0, right: left ? 1920 - 1080 : 0, top: dark ? (left ? 760 : 800) : key.length ? 735 : 790, display: 'flex', justifyContent: 'center', opacity: capOut(t, c)}}>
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

// plain one-line subtitle, centred in its box; optionally on a dark pill, optionally key words in green (same size)
const NormalCaption: React.FC<{t: number; c: Cap; left?: number; right?: number; top: number; pill?: boolean; green?: boolean; size?: number}> = ({t, c, left = 0, right = 0, top, pill, green, size = 50}) => {
  const k = c.key;
  return (
    <div style={{position: 'absolute', left, right, top, display: 'flex', justifyContent: 'center', opacity: capOut(t, c) * (pill ? tween(t, c.s, 0.2, EASE_OUT) : 1)}}>
      <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: size * 0.28, maxWidth: 1400,
        ...(pill ? {background: 'rgba(22,28,24,0.88)', border: '1.5px solid rgba(255,255,255,0.14)', boxShadow: '0 18px 40px -18px rgba(0,0,0,0.8)', padding: `${size * 0.26}px ${size * 0.6}px ${size * 0.32}px`, borderRadius: 999} : {})}}>
        {c.w.map((w, i) => <SmallWord key={i} t={t} at={pill ? c.s + 0.04 : w.at} text={w.t} size={size} color={green && k && i >= k[0] && i < k[1] ? G1 : W} shadow={!pill} />)}
      </div>
    </div>
  );
};

const TAG = EVENTS.find((e) => e.kind === 'nametag')!;
const Captions: React.FC<{t: number; dark: boolean; left?: boolean; photo?: boolean; plain?: number}> = ({t, dark, left, photo, plain}) => {
  const layer = useContext(LayerCtx);
  const o = useO();
  const c = CAPS.find((x) => t >= x.s && t < x.e);
  if (!c) return null;
  if (c.pos === 'depth' && !dark) return layer === 'gfx' || layer === 'media' ? null : <DepthCaption t={t} c={c} />;
  if (layer === 'back') return null;
  // the opening lines say her name and role, which the name tag already shows
  if (o.nm && c.s < TAG.b - 0.1) {
    if (o.nm === 'plain') return <NormalCaption t={t} c={c} top={900} />;
    if (o.nm === 'none' || o.nm === 'center') return null;
  }
  if (plain) return <NormalCaption t={t} c={c} top={plain} />;
  const clipOn = EVENTS.some((e) => e.kind === 'clip' && t >= e.a && t < e.b);
  if (clipOn && o.bd && o.bd !== 'pip') {
    if (o.bd === 'split') return <NormalCaption t={t} c={c} left={860} right={80} top={720} size={54} />;
    return <Media><NormalCaption t={t} c={c} top={950} pill size={46} /></Media>;
  }
  if (photo && o.pc) {
    if (o.pc === 'center') return <NormalCaption t={t} c={c} top={850} />;
    if (o.pc === 'half') return <NormalCaption t={t} c={c} left={120} right={1920 - 1080} top={720} />;
    if (o.pc === 'pill') return <Media><NormalCaption t={t} c={c} top={840} pill /></Media>;
    if (o.pc === 'green') return <NormalCaption t={t} c={c} top={850} green />;
  }
  return <ChestCaption t={t} c={c} dark={dark} left={left} />;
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
const NameTag: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const nm = useO().nm;
  if (nm === 'caption') return null;
  if (nm === 'center')
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 770, display: 'flex', justifyContent: 'center', opacity: vis(t, e.a, e.b)}}>
        <Block t={t} at={e.a} name={e.name} role={e.role} size={74} align="center" />
      </div>
    );
  return (
    <div style={{position: 'absolute', left: 120, top: 420, opacity: vis(t, e.a, e.b)}}>
      <Block t={t} at={e.a} name={e.name} role={e.role} size={68} />
    </div>
  );
};

const Chips: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const opt = useO().chips;
  if (opt && CHIP_OPTS[opt]) return React.createElement(CHIP_OPTS[opt], {t, e});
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

const Stats: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const opt = useO().net;
  if (opt) return <Dark t={t} a={e.a}><Network t={t} e={e} mode={opt} /></Dark>;
  return (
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
};

const Bullets: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const oo = useO();
  const opt = e.a > 60 && oo.bul2 ? oo.bul2 : oo.bul;
  if (opt) return <Dark t={t} a={e.a}><BulletsOpt t={t} e={e} mode={opt} /></Dark>;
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
  const opt = useO().photo;
  if (opt && ['bleed', 'split', 'frame', 'glow'].includes(opt)) return <PhotoMin t={t} e={e} mode={opt} />;
  if (opt) return <PhotoFull t={t} e={e} mode={opt} />;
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
  const opt = useO().c2;
  if (opt && ['glow', 'nodes', 'steps', 'big'].includes(opt)) return <Dark t={t} a={e.a}><Client2Graph t={t} e={e} mode={opt} /></Dark>;
  if (opt) return <Dark t={t} a={e.a}><Client2Opt t={t} e={e} mode={opt} /></Dark>;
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
  const tst = useO().tst;
  if (tst) return <TestimonialOpt t={t} e={e} mode={tst} />;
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
  const pr = useO().pr;
  if (pr) return <Dark t={t} a={e.a}><PriceOpt t={t} e={e} mode={pr} /></Dark>;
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

// ---------- "No unnecessary or fancy supplements just to look complicated" — real photos ----------
const SUPPS = ['supp3', 'supp1', 'supp2'];
const XBadge: React.FC<{p: number; size?: number}> = ({p, size = 110}) => (p <= 0 ? null : (
  <div style={{width: size, height: size, borderRadius: 999, flex: 'none', background: 'linear-gradient(180deg, #FF6363, #E02F2F)', border: `${size * 0.05}px solid #fff`, boxSizing: 'border-box',
    display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 0 34px rgba(255,71,71,0.55), 0 12px 24px -10px rgba(0,0,0,0.7)', scale: `${lerp(Math.min(1.1, p * 1.25), 0.3, 1)}`, opacity: clamp01(p * 3)}}>
    <svg width={size * 0.5} height={size * 0.5} viewBox="0 0 100 100"><path d="M24 24 L76 76 M76 24 L24 76" fill="none" stroke="#fff" strokeWidth={15} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp01(p * 1.4)} /></svg>
  </div>
));
const Strike: React.FC<{p: number}> = ({p}) => (p <= 0 ? null : (
  <div style={{position: 'absolute', left: -14, top: '52%', height: 14, borderRadius: 14, background: '#FF4747', boxShadow: '0 0 24px rgba(255,71,71,0.6)', width: `calc(${clamp01(p) * 100}% + 28px)`}} />
));
const SuppWords: React.FC<{t: number; e: Ev; size?: number; strike?: boolean}> = ({t, e, size = 170, strike = true}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
    <SmallText t={t} at={e.smallAt} text={e.small} size={58} />
    <div style={{position: 'relative'}}>
      {t > e.bigAt - 0.05 ? <BigGreen t={t} at={e.bigAt} text={e.big} size={size} /> : <div style={{height: size}} />}
      {strike ? <Strike p={tween(t, e.bigAt + 0.55, 0.45, EASE_OUT)} /> : null}
    </div>
    <SmallText t={t} at={e.subAt} text={e.sub} size={54} />
  </div>
);
const SuppScene: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const grey = tween(t, e.bigAt + 0.5, 0.6, EASE_OUT);
  if (mode === 'A') {
    // full-screen B-roll of real capsules that drains to grey; the line sits on it, big words struck through
    const o = tween(t, e.a, 0.3, EASE_OUT);
    return (
      <Media style={{position: 'absolute', inset: 0, opacity: o}}>
        <Img src={staticFile('landing/img/supp3.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 55%', scale: `${lerp(clamp01((t - e.a) / 8), 1.12, 1.0)}`,
          filter: `grayscale(${grey}) brightness(${1 - grey * 0.25})`, display: 'block'}} />
        <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 55% at 50% 50%, rgba(0,0,0,0.72), rgba(0,0,0,0.35))'}} />
        <AbsoluteFill style={{display: 'flex', alignItems: 'center', justifyContent: 'center'}}><SuppWords t={t} e={e} size={170} /></AbsoluteFill>
      </Media>
    );
  }
  if (mode === 'B') {
    // three real supplement photos land in a row, each gets a red cross; the line underneath
    const at = (i: number) => e.a + 0.15 + i * 0.35;
    return (
      <AbsoluteFill style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 50, paddingBottom: 40}}>
        <div style={{display: 'flex', gap: 46}}>
          {SUPPS.map((s, i) => {
            const p = tween(t, at(i), 0.55, EASE_OUT);
            const x = tween(t, e.bigAt + 0.2 + i * 0.25, 0.4, EASE_OUT);
            return (
              <div key={s} style={{position: 'relative', opacity: Math.min(1, p * 1.6), translate: `0 ${(1 - p) * 80}px`, scale: `${lerp(p, 0.8, 1)}`, filter: p < 1 ? `blur(${(1 - p) * 10}px)` : undefined}}>
                <Media style={{width: 400, height: 300, borderRadius: 26, overflow: 'hidden', border: '6px solid rgba(255,255,255,0.92)', boxSizing: 'border-box', boxShadow: '0 30px 60px -24px rgba(0,0,0,0.85)'}}>
                  <Img src={staticFile(`landing/img/${s}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: `grayscale(${x}) brightness(${1 - x * 0.3})`, display: 'block'}} />
                </Media>
                <div style={{position: 'absolute', right: -22, top: -22}}><XBadge p={x} size={96} /></div>
              </div>
            );
          })}
        </div>
        <SuppWords t={t} e={e} size={130} />
      </AbsoluteFill>
    );
  }
  if (mode === 'C') {
    // split: a full-height real photo on the left that greys out under a big red cross, the line on black at right
    const p = tween(t, e.a, 0.6, EASE_OUT);
    return (
      <AbsoluteFill>
        <Media style={{position: 'absolute', left: 0, top: 0, width: 900, height: 1080, overflow: 'hidden', opacity: p, maskImage: 'linear-gradient(90deg, #000 78%, transparent 100%)'}}>
          <Img src={staticFile('landing/img/supp2.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '45% 50%', scale: `${lerp(clamp01((t - e.a) / 8), 1.1, 1.0)}`,
            filter: `grayscale(${grey}) brightness(${1 - grey * 0.3})`, display: 'block'}} />
          <div style={{position: 'absolute', left: 450 - 110, top: 540 - 110}}><XBadge p={tween(t, e.bigAt + 0.5, 0.45, EASE_OUT)} size={220} /></div>
        </Media>
        <div style={{position: 'absolute', left: 900, right: 40, top: 0, bottom: 40, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><SuppWords t={t} e={e} size={112} /></div>
      </AbsoluteFill>
    );
  }
  // D: real supplement photos stream out of the depth (like the 2022 screen), greyed, the line struck through in the middle
  const N = 18;
  return (
    <AbsoluteFill style={{perspective: 900, perspectiveOrigin: '50% 45%'}}>
      {Array.from({length: N}).map((_, i) => {
        const ang = (i / N) * Math.PI * 2 + i * 0.9;
        const z = ((t - e.a) * 520 + i * 190) % (N * 190) - (N * 190 - 500);
        const k = 900 / Math.max(60, 900 - z);
        const px = 960 + Math.cos(ang) * 760 * k, py = 486 + (470 + Math.sin(ang) * 420 - 486) * k;
        const gap = Math.max(Math.abs(px - 960) - (600 + 130 * k), Math.abs(py - 520) - (230 + 150 * k));
        const op = clamp01((z + 1100) / 500) * clamp01((560 - z) / 300) * tween(t, e.a, 0.4) * clamp01(gap / 70);
        return (
          <div key={i} style={{position: 'absolute', left: 960 - 150 + Math.cos(ang) * 760, top: 470 - 110 + Math.sin(ang) * 420, transform: `translateZ(${z}px)`, opacity: op}}>
            <Media style={{width: 300, height: 220, borderRadius: 18, overflow: 'hidden', border: '4px solid rgba(255,255,255,0.85)', boxSizing: 'border-box'}}>
              <Img src={staticFile(`landing/img/${SUPPS[(i * 7) % 3]}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${30 + ((i * 37) % 40)}% ${30 + ((i * 53) % 40)}%`, scale: `${1 + ((i * 13) % 5) * 0.12}`,
                filter: `grayscale(${0.3 + 0.7 * grey})`, display: 'block'}} />
            </Media>
          </div>
        );
      })}
      <div style={{position: 'absolute', zIndex: 5, left: 960 - 700, top: 540 - 330, width: 1400, height: 600, borderRadius: 999, background: 'radial-gradient(closest-side, rgba(3,8,6,0.97) 55%, rgba(3,8,6,0.8) 75%, rgba(3,8,6,0) 100%)'}} />
      <div style={{position: 'absolute', zIndex: 6, left: 0, right: 0, top: 0, bottom: 40, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><SuppWords t={t} e={e} size={160} /></div>
    </AbsoluteFill>
  );
};

const Hero: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const oo = useO();
  if (e.icon === 'pill' && oo.sp) return <Dark t={t} a={e.a}><SuppScene t={t} e={e} mode={oo.sp} /></Dark>;
  if (e.big === '2022' && oo.yr) return <Dark t={t} a={e.a}><Journey t={t} e={e} mode={oo.yr} /></Dark>;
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
  const oo = useO();
  if (oo.ct) return <Dark t={t} a={e.a}><CertsX t={t} e={e} mode={oo.ct} /></Dark>;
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
      <div style={{position: 'absolute', left: 0, right: 0, top: 870, display: 'flex', justifyContent: 'center'}}>
        <Button t={t} at={e.steps[0].at} text="Book your ₹99 call" size={56} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- end screen options: PeakX logo on the dark green grid ----------
const LOGO = 'landing/img/peakx_logo.png';   // 1430 x 512, white "Peak" + neon green X
const Logo: React.FC<{w: number; style?: React.CSSProperties}> = ({w, style}) => (
  <Img src={staticFile(LOGO)} style={{width: w, height: Math.round((w * 512) / 1430), display: 'block', ...style}} />
);
const EndCardOpt: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const a = e.a, k = tween(t, a, 0.7, EASE_OUT);
  const tag = (at: number, size = 50) => <SmallText t={t} at={at} text="Fitness that works around your life" size={size} color="rgba(255,255,255,0.82)" />;
  const btn = (at: number) => <Button t={t} at={at} text="Book your ₹99 call" size={54} />;
  if (mode === 'B') {
    // light sweep: the logo lands, a green beam sweeps across it, a soft ring pulses behind
    const sweep = tween(t, a + 0.45, 0.9, EASE_IN_OUT);
    const ring = clamp01((t - a - 0.3) / 1.6);
    return (
      <Dark t={t} a={a}>
        <div style={{position: 'absolute', left: 960 - 330, top: 330 - 330, width: 660, height: 660, borderRadius: 999, border: `3px solid ${G1}`, opacity: (1 - ring) * 0.6, scale: `${lerp(ring, 0.6, 1.5)}`, boxShadow: `0 0 40px ${G1}`}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 210, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34}}>
          <div style={{position: 'relative', opacity: k, scale: `${lerp(k, 0.85, 1)}`, filter: k < 1 ? `blur(${(1 - k) * 14}px)` : undefined, overflow: 'hidden'}}>
            <Logo w={860} />
            <div style={{position: 'absolute', top: -40, bottom: -40, width: 180, left: lerp(sweep, -260, 1000), background: 'linear-gradient(100deg, transparent, rgba(160,255,190,0.55), transparent)', rotate: '14deg', mixBlendMode: 'screen'}} />
          </div>
          {tag(a + 0.6)}
          <div style={{marginTop: 18}}>{btn(a + 0.95)}</div>
        </div>
      </Dark>
    );
  }
  if (mode === 'C') {
    // community network: glowing people-dots on rings, linked by lines, turning slowly behind the logo
    const nodes = Array.from({length: 28}, (_, i) => {
      const ring = i % 3, r = [300, 430, 560][ring], ang = (i * 137.5 * Math.PI) / 180 + t * (ring % 2 ? 0.18 : -0.12);
      return {x: 960 + Math.cos(ang) * r * 1.45, y: 400 + Math.sin(ang) * r * 0.62, at: a + 0.05 + (i % 14) * 0.05};
    });
    return (
      <Dark t={t} a={a}>
        <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
          {nodes.map((n, i) => {
            const m = nodes[(i + 3) % nodes.length], q = appear(t, Math.max(n.at, m.at) + 0.2, 0.5);
            return <line key={'l' + i} x1={n.x} y1={n.y} x2={lerp(q, n.x, m.x)} y2={lerp(q, n.y, m.y)} stroke={G1} strokeOpacity={0.28} strokeWidth={2} />;
          })}
          {nodes.map((n, i) => {
            const q = pop(t, n.at, 0.4);
            return <circle key={'c' + i} cx={n.x} cy={n.y} r={Math.max(0.01, q) * (i % 4 === 0 ? 13 : 8)} fill={i % 4 === 0 ? G1 : '#BFF5CF'} style={{filter: `drop-shadow(0 0 10px ${G1})`}} />;
          })}
        </svg>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse 38% 30% at 50% 37%, rgba(3,8,6,0.92), rgba(3,8,6,0))'}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 250, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30}}>
          <div style={{opacity: k, scale: `${lerp(k, 0.8, 1)}`, filter: k < 1 ? `blur(${(1 - k) * 14}px)` : undefined}}><Logo w={760} /></div>
          <SmallText t={t} at={a + 0.6} text="500+ clients · 1 lakh+ women in the community" size={44} color="rgba(255,255,255,0.8)" />
          <div style={{marginTop: 14}}>{btn(a + 0.95)}</div>
        </div>
      </Dark>
    );
  }
  if (mode === 'D') {
    // giant X: the X from the logo draws itself huge and faint behind, the logo settles in front
    const draw = tween(t, a, 1.1, EASE_OUT);
    return (
      <Dark t={t} a={a}>
        <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, opacity: 0.55}}>
          {[[560, -80, 1360, 1160], [1360, -80, 560, 1160]].map(([x1, y1, x2, y2], i) => (
            <line key={i} x1={x1} y1={y1} x2={lerp(draw, x1, x2)} y2={lerp(draw, y1, y2)} stroke={G1} strokeOpacity={0.35} strokeWidth={70} strokeLinecap="round" style={{filter: `drop-shadow(0 0 30px ${G1})`}} />
          ))}
        </svg>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse 36% 26% at 50% 34%, rgba(3,8,6,0.95), rgba(3,8,6,0))'}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 230, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34}}>
          <div style={{opacity: k, scale: `${lerp(k, 1.25, 1)}`, filter: k < 1 ? `blur(${(1 - k) * 16}px)` : undefined}}><Logo w={820} /></div>
          {tag(a + 0.65)}
          <div style={{marginTop: 18}}>{btn(a + 1.0)}</div>
        </div>
      </Dark>
    );
  }
  // A: clean logo reveal: the logo rises out of a blur with a green glow under it, tagline and button below
  return (
    <Dark t={t} a={a}>
      <div style={{position: 'absolute', left: 960 - 520, top: 120, width: 1040, height: 520, borderRadius: 999, background: 'radial-gradient(ellipse, rgba(59,224,106,0.30), rgba(59,224,106,0) 65%)', opacity: k}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 220, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34}}>
        <div style={{opacity: k, translate: `0 ${(1 - k) * 60}px`, filter: k < 1 ? `blur(${(1 - k) * 18}px)` : undefined}}><Logo w={880} /></div>
        {tag(a + 0.55)}
        <div style={{marginTop: 18}}>{btn(a + 0.9)}</div>
      </div>
    </Dark>
  );
};

const EndCard: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const ecm = useO().ec;
  if (ecm) return <EndCardOpt t={t} e={e} mode={ecm} />;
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
  const oo = useO();
  if (oo.bd) return <ClipOpt t={t} e={e} mode={oo.bd} />;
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


// Her own portrait badminton clip inside the landscape frame (props.o.bd)
const BAD_SRC = 'badminton_bhavika.mp4', BAD_FROM = 3.4;
const BadVid: React.FC<{e: Ev; w: number; h: number; style?: React.CSSProperties}> = ({e, w, h, style}) => {
  const layer = useContext(LayerCtx);
  return layer !== 'gfx' ? (
    <Sequence from={Math.round(e.a * FPS)} durationInFrames={Math.round((e.b - e.a + 0.4) * FPS)} layout="none">
      <OffthreadVideo src={staticFile(`landing/${BAD_SRC}`)} startFrom={Math.round(BAD_FROM * FPS)} muted style={{width: w, height: h, objectFit: 'cover', display: 'block', ...style}} />
    </Sequence>
  ) : null;
};
const ClipOpt: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const k = tween(t, e.a, e.b - e.a, (x: number) => x);
  const p = tween(t, e.a - 0.02, 0.5, EASE_OUT);
  const cardIn: React.CSSProperties = {opacity: Math.min(1, p * 1.5), scale: `${lerp(p, 0.9, 1)}`, filter: p < 1 ? `blur(${(1 - p) * 12}px)` : undefined};
  const frame = (w: number, h: number) => (
    <Media style={{width: w + 12, height: h + 12, padding: 6, background: W, borderRadius: 34, boxShadow: '0 40px 80px -30px rgba(0,0,0,0.85)'}}>
      <div style={{width: w, height: h, borderRadius: 28, overflow: 'hidden'}}><BadVid e={e} w={w} h={h} style={{scale: `${lerp(k, 1, 1.06)}`}} /></div>
    </Media>
  );
  if (mode === 'blur')
    return (
      <AbsoluteFill style={{background: '#000'}}>
        <Media style={{position: 'absolute', inset: -80, filter: 'blur(40px) brightness(0.55) saturate(1.1)'}}><BadVid e={e} w={2080} h={1240} /></Media>
        <div style={{position: 'absolute', left: (1920 - 500 - 12) / 2, top: 30, ...cardIn}}>{frame(500, 888)}</div>
      </AbsoluteFill>
    );
  if (mode === 'triple')
    return (
      <AbsoluteFill style={{background: '#000'}}>
        {[-1, 0, 1].map((i) => (
          <Media key={i} style={{position: 'absolute', left: 640 * (i + 1), top: 0, width: 640, height: 1080, overflow: 'hidden', opacity: i === 0 ? 1 : Math.min(1, p * 1.5) * 0.9}}>
            <div style={{filter: i === 0 ? undefined : 'blur(6px) brightness(0.45) saturate(0.8)', translate: `0 ${i === 0 ? 0 : (1 - p) * 140 * i}px`}}>
              <BadVid e={e} w={640} h={1138} style={{transform: i === 1 ? 'scaleX(-1)' : undefined}} />
            </div>
          </Media>
        ))}
        <div style={{position: 'absolute', left: 640, top: 0, width: 4, height: 1080, background: G1, boxShadow: `0 0 24px ${G1}`, opacity: 0.8}} />
        <div style={{position: 'absolute', left: 1276, top: 0, width: 4, height: 1080, background: G1, boxShadow: `0 0 24px ${G1}`, opacity: 0.8}} />
      </AbsoluteFill>
    );
  if (mode === 'split') {
    const caps = CAPS.filter((c) => c.s < e.b && c.e > e.a);
    return (
      <Dark t={t} a={e.a}>
        <div style={{position: 'absolute', left: 250, top: 50, ...cardIn}}>{frame(518, 920)}</div>
        <div style={{position: 'absolute', left: 860, right: 80, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
          <SmallText t={t} at={e.a + 0.2} text="Former" size={52} color="rgba(255,255,255,0.75)" />
          {t > e.a + 0.45 ? <BigGreen t={t} at={e.a + 0.5} text="National-level" size={150} /> : <div style={{height: 150}} />}
          <SmallText t={t} at={e.a + 0.75} text="badminton player" size={70} />
        </div>
      </Dark>
    );
  }
  // pip: she keeps talking, the clip sits beside her like the Times Square card
  return (
    <div style={{position: 'absolute', left: 1920 - 90 - 432 - 12, top: 140, ...cardIn}}>
      {frame(432, 768)}
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// Option designs for the first minute (props.o): chips / net / bul / photo / c2
// ------------------------------------------------------------------------------------------------
const HAND = 'Caveat';
loadFont({family: HAND, url: staticFile('fonts/Caveat.ttf'), weight: '400 700'});
const appear = (t: number, at: number, d = 0.45) => tween(t, at - 0.04, d, EASE_OUT);
const riseIn = (p: number, px = 26): React.CSSProperties => ({opacity: p, translate: `0 ${(1 - p) * px}px`, filter: p < 1 ? `blur(${(1 - p) * 10}px)` : undefined});
const Check: React.FC<{t: number; at: number; size: number}> = ({t, at, size}) => {
  const p = appear(t, at, 0.35), d = appear(t, at + 0.12, 0.3);
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" style={{flex: 'none', scale: `${lerp(p, 0.4, 1)}`, opacity: p}}>
      <circle cx="20" cy="20" r="19" fill={G2} />
      <path d="M11 20.5l6 6 12-13" fill="none" stroke={W} strokeWidth="4.2" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="30" strokeDashoffset={30 * (1 - d)} />
    </svg>
  );
};

// --- side point lists ---------------------------------------------------------------------------
const chipTop = (n: number, rowH: number, extra = 0) => Math.max(150, 430 - (n * rowH + extra) / 2);
/** A: white card, green ticks check in one by one */
const ChipCard: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b), p = appear(t, e.a, 0.5), n = e.items.length, rowH = n > 4 ? 64 : 76;
  return (
    <div style={{position: 'absolute', left: 1920 - 110 - 560, top: chipTop(n, rowH, 60), width: 560, opacity: o * Math.min(1, p * 1.5), translate: `${(1 - p) * 60}px 0`,
      background: 'rgba(255,255,255,0.96)', borderRadius: 30, padding: '30px 36px', boxShadow: '0 40px 80px -30px rgba(0,0,0,0.55)', display: 'flex', flexDirection: 'column', gap: n > 4 ? 14 : 20}}>
      {e.items.map((it: any, i: number) => {
        const q = appear(t, it.at);
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, height: rowH - (n > 4 ? 14 : 20), ...riseIn(q, 16)}}>
            <Check t={t} at={it.at} size={n > 4 ? 42 : 48} />
            <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: n > 4 ? 40 : 46, color: INK_TEXT, letterSpacing: -0.8, whiteSpace: 'nowrap'}}>{it.text}</span>
          </div>
        );
      })}
    </div>
  );
};
/** B: no boxes, big ink type on the wall; the newest line in green, older lines step back */
const ChipStack: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  if (e.head) return <ChipHead t={t} e={e} />;
  const o = vis(t, e.a, e.b), n = e.items.length, rowH = n > 4 ? 70 : 84;
  const cur = e.items.filter((it: any) => t >= it.at - 0.05).length - 1;
  return (
    <div style={{position: 'absolute', right: 110, top: chipTop(n, rowH), opacity: o, display: 'flex', flexDirection: 'column', alignItems: 'flex-end'}}>
      {e.items.map((it: any, i: number) => {
        const q = appear(t, it.at), now = i === cur;
        const old = i < cur ? tween(t, e.items[i + 1].at - 0.05, 0.3, EASE_OUT) : 0;
        return (
          <div key={i} style={{height: rowH, display: 'flex', alignItems: 'center', gap: 18, ...riseIn(q, 30), opacity: q * lerp(old, 1, 0.42)}}>
            <span style={{fontFamily: MONT, fontWeight: 900, fontSize: n > 4 ? 50 : 52, letterSpacing: -1.6, whiteSpace: 'nowrap', lineHeight: 1,
              ...(now ? GREEN_DEEP : {color: INK_TEXT}), filter: 'drop-shadow(0 0 18px rgba(255,255,255,0.9))'}}>{it.text}</span>
            <div style={{width: 10, height: n > 4 ? 46 : 58, borderRadius: 9, background: now ? G2 : INK_TEXT, opacity: now ? 1 : 0.35}} />
          </div>
        );
      })}
    </div>
  );
};
/** B with a heading: a small ink heading, the certificate names big under it; the newest name in green */
const ChipHead: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b);
  const items = e.items.slice(1), rowH = 96;
  const hp = appear(t, e.a, 0.5);
  const cur = items.filter((it: any) => t >= it.at - 0.05).length - 1;
  const bar = tween(t, e.a + 0.15, 0.5, EASE_OUT);
  return (
    <div style={{position: 'absolute', right: 120, top: 250, opacity: o, display: 'flex', flexDirection: 'column', alignItems: 'flex-end'}}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 12, ...riseIn(hp, 24)}}>
        <span style={{fontFamily: MONT, fontWeight: 800, fontSize: 46, letterSpacing: -1, color: INK_TEXT, whiteSpace: 'nowrap', filter: 'drop-shadow(0 0 16px rgba(255,255,255,0.9))'}}>{e.head}</span>
        <div style={{width: 120 * bar, height: 7, borderRadius: 9, background: G2}} />
      </div>
      <div style={{height: 14}} />
      {items.map((it: any, i: number) => {
        const q = appear(t, it.at), now = i === cur;
        const old = i < cur ? tween(t, items[i + 1].at - 0.05, 0.3, EASE_OUT) : 0;
        return (
          <div key={i} style={{height: rowH, display: 'flex', alignItems: 'center', ...riseIn(q, 34), opacity: q * lerp(old, 1, 0.5)}}>
            <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 84, letterSpacing: -2.5, whiteSpace: 'nowrap', lineHeight: 1,
              ...(now ? GREEN_DEEP : {color: INK_TEXT}), filter: 'drop-shadow(0 0 18px rgba(255,255,255,0.9))'}}>{it.text}</span>
          </div>
        );
      })}
    </div>
  );
};
/** C: one point at a time, big, with its 3D icon; a small counter shows progress */
const ChipSwap: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b), n = e.items.length;
  const cur = Math.max(0, e.items.filter((it: any) => t >= it.at - 0.05).length - 1);
  const it = e.items[cur], q = appear(t, it.at, 0.5);
  const nx = e.items[cur + 1], out = nx ? tween(t, nx.at - 0.2, 0.15, EASE_IN) : 0;
  return (
    <div style={{position: 'absolute', left: 1920 - 90 - 640, top: 170, width: 640, height: 560, opacity: o, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 18}}>
      <div style={{opacity: 1 - out}}>
        <div key={cur}><Enter3D t={t} at={it.at} from="right" float={0.6}><Icon name={it.icon} size={230} /></Enter3D></div>
      </div>
      <div style={{background: 'rgba(255,255,255,0.95)', borderRadius: 26, padding: '16px 34px 20px', boxShadow: '0 30px 60px -26px rgba(0,0,0,0.55)', ...riseIn(q, 24), opacity: q * (1 - out)}}>
        <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 66, letterSpacing: -2, whiteSpace: 'nowrap', ...GREEN_DEEP}}>{it.text}</span>
      </div>
      <div style={{display: 'flex', gap: 10, marginTop: 6}}>
        {e.items.map((_: any, i: number) => <div key={i} style={{width: i === cur ? 40 : 14, height: 14, borderRadius: 9, background: i <= cur ? G2 : 'rgba(14,17,15,0.3)', boxShadow: '0 0 0 3px rgba(255,255,255,0.85)'}} />)}
      </div>
    </div>
  );
};
/** D: dark glass panel with a green edge; 3D icons in one straight column */
const ChipGlass: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const o = vis(t, e.a, e.b), p = appear(t, e.a, 0.5), n = e.items.length, rowH = n > 4 ? 70 : 84;
  return (
    <div style={{position: 'absolute', left: 1920 - 110 - 560, top: chipTop(n, rowH, 50), width: 560, opacity: o * Math.min(1, p * 1.5), translate: `${(1 - p) * 60}px 0`,
      background: 'rgba(10,16,12,0.78)', backdropFilter: 'blur(14px)', borderRadius: 26, padding: '26px 30px', borderLeft: `8px solid ${G1}`, boxShadow: '0 40px 80px -30px rgba(0,0,0,0.6)'}}>
      {e.items.map((it: any, i: number) => {
        const q = appear(t, it.at);
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, height: rowH, ...riseIn(q, 16)}}>
            <Icon name={it.icon} size={n > 4 ? 50 : 60} />
            <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: n > 4 ? 40 : 46, color: W, letterSpacing: -0.6, whiteSpace: 'nowrap'}}>{it.text}</span>
          </div>
        );
      })}
    </div>
  );
};
const CHIP_OPTS: Record<string, React.FC<{t: number; e: Ev}>> = {card: ChipCard, stack: ChipStack, swap: ChipSwap, glass: ChipGlass};

// --- community network ----------------------------------------------------------------------------
const SKIN = ['#F2C7A5', '#E0A982', '#C68A62', '#9C6644', '#F5D4B8', '#B97B56'];
const HAIR = ['#2B1B14', '#4A2E1F', '#16110E', '#6B4428', '#2E2018', '#3B2417'];
const Person: React.FC<{size: number; i: number; ring?: boolean}> = ({size, i, ring}) => (
  <svg width={size} height={size} viewBox="0 0 64 64" style={{display: 'block'}}>
    <defs><clipPath id={`pc${i}`}><circle cx="32" cy="32" r="30" /></clipPath></defs>
    <circle cx="32" cy="32" r="31" fill={ring ? G1 : 'rgba(255,255,255,0.9)'} />
    <g clipPath={`url(#pc${i})`}>
      <rect x="0" y="0" width="64" height="64" fill={['#123A22', '#0F2E1C', '#1A4A2C'][i % 3]} />
      <path d="M14 30c0-14 8-20 18-20s18 6 18 20v14H14z" fill={HAIR[i % 6]} />
      <circle cx="32" cy="29" r="10.5" fill={SKIN[i % 6]} />
      <path d="M10 66c1-13 10-20 22-20s21 7 22 20z" fill={['#3BE06A', '#F4F4F4', '#13B13E', '#A8E6BF'][i % 4]} />
    </g>
  </svg>
);
const Counter: React.FC<{t: number; e: Ev; x: number; y: number; align?: 'center' | 'flex-start'}> = ({t, e, x, y, align = 'flex-start'}) => {
  const [a, b] = e.items;
  const second = t >= b.at - 0.1;
  const it = second ? b : a;
  const c = tween(t, a.at, 1.4, EASE_OUT);
  const txt = second ? `1${b.suffix}` : `${Math.round(lerp(c, 0, 500))}+`;
  const sw = second ? tween(t, b.at - 0.1, 0.4, EASE_OUT) : 1;
  return (
    <div style={{position: 'absolute', left: x, top: y, display: 'flex', flexDirection: 'column', alignItems: align, ...riseIn(appear(t, a.at - 0.2), 20)}}>
      <div key={second ? 2 : 1} style={{...riseIn(sw, 30)}}>
        <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 150, letterSpacing: -5, lineHeight: 1, ...GREEN_TEXT, filter: GLOW, whiteSpace: 'nowrap'}}>{txt}</div>
        <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 44, color: 'rgba(255,255,255,0.85)', marginTop: 10, textAlign: align === 'center' ? 'center' : 'left'}}>{it.label}</div>
      </div>
    </div>
  );
};
type Node = {x: number; y: number; at: number; s: number; z?: number};
const Edges: React.FC<{nodes: Node[]; pairs: [number, number][]; t: number; color?: string}> = ({nodes, pairs, t, color = G1}) => (
  <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
    {pairs.map(([i, j], k) => {
      const a = nodes[i], b = nodes[j];
      const p = tween(t, Math.max(a.at, b.at) + 0.05, 0.4, EASE_OUT);
      if (p <= 0) return null;
      const depth = Math.min(a.z ?? 1, b.z ?? 1);
      return <line key={k} x1={a.x} y1={a.y} x2={lerp(p, a.x, b.x)} y2={lerp(p, a.y, b.y)} stroke={color} strokeWidth={2.4} strokeOpacity={0.55 * depth} strokeLinecap="round" />;
    })}
  </svg>
);
const Nodes: React.FC<{nodes: Node[]; t: number; avatars?: boolean}> = ({nodes, t, avatars = true}) => (
  <>
    {nodes.map((n, i) => {
      const p = pop(t, n.at, 0.3);
      if (p <= 0) return null;
      return (
        <div key={i} style={{position: 'absolute', left: n.x - n.s / 2, top: n.y - n.s / 2, width: n.s, height: n.s, scale: `${p}`, opacity: Math.min(1, p * 2) * (n.z ?? 1),
          filter: 'drop-shadow(0 8px 16px rgba(0,0,0,0.5))'}}>
          {avatars ? <Person size={n.s} i={i} /> : <div style={{width: n.s, height: n.s, borderRadius: 99, background: G1, boxShadow: `0 0 ${n.s}px ${G1}`}} />}
        </div>
      );
    })}
  </>
);
const Network: React.FC<{t: number; e: Ev; mode: string; bare?: boolean}> = ({t, e, mode, bare}) => {
  const [, b] = e.items;
  if (mode === 'combo') {
    // 500+: the globe of people; at 1 lakh+ it flies past and the network around Bhavika builds in its place
    const sw = tween(t, b.at - 0.2, 0.55, EASE_IN_OUT);
    return (
      <AbsoluteFill>
        {sw < 1 ? <AbsoluteFill style={{opacity: 1 - sw, scale: `${lerp(sw, 1, 1.35)}`, filter: sw > 0 ? `blur(${sw * 8}px)` : undefined}}><Network t={t} e={e} mode="globe" bare /></AbsoluteFill> : null}
        {t > b.at - 0.3 ? <AbsoluteFill style={{opacity: tween(t, b.at - 0.15, 0.4, EASE_OUT)}}><Network t={t} e={{...e, a: b.at - 0.5}} mode="orbit" bare /></AbsoluteFill> : null}
        <Counter t={t} e={e} x={150} y={380} />
      </AbsoluteFill>
    );
  }
  const t0 = e.a + 0.25, rot = (t - e.a) * 0.16;
  const big = tween(t, b.at - 0.1, 0.9, EASE_OUT);
  if (mode === 'ring') {
    const cx = 960, cy = 540, R = 380, N = 18;
    const nodes: Node[] = Array.from({length: N}, (_, i) => {
      const a = (i / N) * Math.PI * 2 + rot - Math.PI / 2;
      return {x: cx + Math.cos(a) * R * 1.25, y: cy + Math.sin(a) * R * 0.95, at: t0 + i * 0.13, s: 86};
    });
    const outer: Node[] = Array.from({length: 54}, (_, i) => {
      const a = (i / 54) * Math.PI * 2 - rot * 0.6;
      return {x: cx + Math.cos(a) * 620, y: cy + Math.sin(a) * 470, at: b.at - 0.1 + i * 0.012, s: 16};
    });
    const pairs: [number, number][] = [];
    for (let i = 0; i < N; i++) { pairs.push([i, (i + 1) % N]); pairs.push([i, (i + 5) % N]); }
    return (
      <AbsoluteFill>
        <Edges nodes={nodes} pairs={pairs} t={t} />
        <Nodes nodes={outer} t={t} avatars={false} />
        <Nodes nodes={nodes} t={t} />
        <Counter t={t} e={e} x={960 - 300} y={420} align="center" />
        <div style={{position: 'absolute', left: 660, width: 600, top: 0}} />
      </AbsoluteFill>
    );
  }
  if (mode === 'orbit') {
    const cx = 1260, cy = 520;
    const inner: Node[] = Array.from({length: 8}, (_, i) => {
      const a = (i / 8) * Math.PI * 2 + rot * 1.4;
      return {x: cx + Math.cos(a) * 230, y: cy + Math.sin(a) * 230, at: t0 + 0.3 + i * 0.12, s: 78};
    });
    const outerN: Node[] = Array.from({length: 14}, (_, i) => {
      const a = (i / 14) * Math.PI * 2 - rot;
      return {x: cx + Math.cos(a) * 410, y: cy + Math.sin(a) * 400, at: t0 + 1.2 + i * 0.1, s: 62};
    });
    const nodes = [{x: cx, y: cy, at: t0, s: 0}, ...inner, ...outerN];
    const pairs: [number, number][] = [];
    for (let i = 1; i <= 8; i++) pairs.push([0, i]);
    for (let j = 0; j < 14; j++) {
      const a = Math.atan2(outerN[j].y - cy, outerN[j].x - cx);
      let best = 1, bd = 9;
      inner.forEach((n, i) => { const d = Math.abs(Math.atan2(Math.sin(Math.atan2(n.y - cy, n.x - cx) - a), Math.cos(Math.atan2(n.y - cy, n.x - cx) - a))); if (d < bd) { bd = d; best = i + 1; } });
      pairs.push([best, 9 + j]);
      pairs.push([9 + j, 9 + ((j + 1) % 14)]);
    }
    const cp = pop(t, t0, 0.4);
    return (
      <AbsoluteFill>
        {[230, 410].map((r) => <div key={r} style={{position: 'absolute', left: cx - r, top: cy - r, width: r * 2, height: r * 2, borderRadius: '50%', border: '2px dashed rgba(59,224,106,0.18)', opacity: cp}} />)}
        <Edges nodes={nodes} pairs={pairs} t={t} />
        <Nodes nodes={[...inner, ...outerN]} t={t} />
        <div style={{position: 'absolute', left: cx - 95, top: cy - 95, width: 190, height: 190, borderRadius: '50%', padding: 7, background: `linear-gradient(180deg, ${G1}, ${G2})`, scale: `${Math.max(0.01, cp)}`, boxShadow: `0 0 60px rgba(59,224,106,0.45)`}}>
          <Media><Img src={staticFile('landing/img/selfie.jpg')} style={{width: 176, height: 176, borderRadius: '50%', objectFit: 'cover', objectPosition: '50% 22%', display: 'block'}} /></Media>
        </div>
        {bare ? null : <Counter t={t} e={e} x={150} y={380} />}
      </AbsoluteFill>
    );
  }
  if (mode === 'globe') {
    const cx = 1240, cy = 530, R = 380, N = 150;
    const pts = Array.from({length: N}, (_, i) => {
      const y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), th = i * 2.39996;
      return [Math.cos(th) * r, y, Math.sin(th) * r];
    });
    const ang = rot * 2.2, tilt = -0.32;
    const nodes: Node[] = pts.map(([x, y, z], i) => {
      const x1 = x * Math.cos(ang) + z * Math.sin(ang), z1 = -x * Math.sin(ang) + z * Math.cos(ang);
      const y2 = y * Math.cos(tilt) - z1 * Math.sin(tilt), z2 = y * Math.sin(tilt) + z1 * Math.cos(tilt);
      const depth = (z2 + 1.3) / 2.3;
      const order = (i * 37) % N;
      return {x: cx + x1 * R, y: cy + y2 * R, at: order < 60 ? t0 + order * 0.04 : b.at - 0.1 + (order - 60) * 0.008, s: lerp(depth, 8, 22), z: depth};
    });
    const pairs: [number, number][] = [];
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      const d = Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1], pts[i][2] - pts[j][2]);
      if (d < 0.27) pairs.push([i, j]);
    }
    const back = nodes.map((n, i) => ({...n, i}));
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: cx - R - 40, top: cy - R - 40, width: (R + 40) * 2, height: (R + 40) * 2, borderRadius: '50%', background: 'radial-gradient(circle, rgba(59,224,106,0.10), rgba(0,0,0,0) 70%)'}} />
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: appear(t, e.a, 0.6)}}>
          {pairs.map(([i, j], q) => <line key={q} x1={nodes[i].x} y1={nodes[i].y} x2={nodes[j].x} y2={nodes[j].y} stroke="rgba(255,255,255,0.10)" strokeWidth={1.5} strokeOpacity={Math.min(nodes[i].z!, nodes[j].z!)} />)}
          {nodes.map((n, q) => <circle key={q} cx={n.x} cy={n.y} r={n.s * 0.22} fill="rgba(255,255,255,0.35)" opacity={n.z} />)}
        </svg>
        <Edges nodes={nodes} pairs={pairs} t={t} />
        <Nodes nodes={back} t={t} avatars={false} />
        {[3, 21, 44, 67, 88, 109, 128].map((i, k) => {
          const n = nodes[i];
          if ((n.z ?? 0) < 0.55) return null;
          return <div key={k} style={{position: 'absolute', left: n.x - 34, top: n.y - 34, opacity: pop(t, n.at) * n.z!}}><Person size={68} i={k} /></div>;
        })}
        {bare ? null : <Counter t={t} e={e} x={150} y={380} />}
      </AbsoluteFill>
    );
  }
  // web: people join on a golden-angle spiral, each linking to the nearest people already in
  const cx = 1240, cy = 540, N = 26;
  const base: Node[] = Array.from({length: N}, (_, i) => {
    const r = 70 + Math.sqrt(i) * 78, a = i * 2.39996 + rot;
    return {x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r * 0.9, at: t0 + i * 0.1, s: i < 18 ? 70 : 58};
  });
  const pairs: [number, number][] = [];
  for (let i = 1; i < N; i++) {
    const d = base.slice(0, i).map((n, j) => [Math.hypot(n.x - base[i].x, n.y - base[i].y), j] as [number, number]).sort((p, q) => p[0] - q[0]);
    d.slice(0, 2).forEach(([, j]) => pairs.push([j, i]));
  }
  const dots: Node[] = Array.from({length: 70}, (_, i) => {
    const r = 470 + (i % 5) * 26, a = i * 2.39996 - rot * 0.5;
    return {x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r * 0.86, at: b.at - 0.1 + i * 0.01, s: 12};
  });
  return (
    <AbsoluteFill style={{scale: `${lerp(big, 1, 0.92)}`}}>
      <Edges nodes={base} pairs={pairs} t={t} />
      <Nodes nodes={dots} t={t} avatars={false} />
      <Nodes nodes={base} t={t} />
      <Counter t={t} e={e} x={150} y={380} />
    </AbsoluteFill>
  );
};

// --- bullet screen ---------------------------------------------------------------------------------
const Title: React.FC<{t: number; e: Ev; x?: number; y: number; center?: boolean; size?: number}> = ({t, e, x = 0, y, center, size = 46}) => (
  <div style={{position: 'absolute', left: center ? 0 : x, right: center ? 0 : undefined, top: y, display: 'flex', justifyContent: center ? 'center' : 'flex-start', columnGap: 14}}>
    {e.title.split(' ').map((w: string, i: number) => <SmallWord key={i} t={t} at={e.a + 0.1 + i * 0.07} text={w} size={size} color="rgba(255,255,255,0.7)" shadow={false} />)}
  </div>
);
const BulletsOpt: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const n = e.items.length;
  const cur = e.items.filter((it: any) => t >= it.at - 0.05).length - 1;
  if (mode === 'num' || mode === 'tick' || mode === 'grid2') {
    const two = mode === 'grid2';
    const cw = two ? 640 : 380, ch = two ? 230 : 460, gap = two ? 36 : 30;
    const cols = two ? 2 : n, x0 = (1920 - (cols * cw + (cols - 1) * gap)) / 2;
    return (
      <AbsoluteFill>
        <Title t={t} e={e} y={two ? 150 : 140} center size={50} />
        {e.items.map((it: any, i: number) => {
          const p = tween(t, it.at - 0.08, 0.6, EASE_OUT);
          const on = i === cur, done = i <= cur;
          const cx = x0 + (i % cols) * (cw + gap), cy = (two ? 250 : 250) + Math.floor(i / cols) * (ch + gap);
          return (
            <div key={i} style={{position: 'absolute', left: cx, top: cy, width: cw, height: ch, perspective: 1200}}>
              <div style={{width: '100%', height: '100%', borderRadius: 30, background: on ? 'linear-gradient(180deg, rgba(59,224,106,0.22), rgba(19,177,62,0.08))' : 'rgba(255,255,255,0.06)',
                border: `2px solid ${on ? 'rgba(59,224,106,0.75)' : 'rgba(255,255,255,0.12)'}`, boxShadow: on ? '0 0 60px rgba(59,224,106,0.25)' : 'none', position: 'relative',
                display: 'flex', flexDirection: two ? 'row' : 'column', alignItems: 'center', justifyContent: two ? 'flex-start' : 'center', gap: two ? 30 : 28, padding: two ? '0 40px' : 26,
                opacity: Math.min(1, p * 1.4), transform: `translateY(${(1 - p) * 120}px) rotateX(${(1 - p) * 55}deg)`, transformOrigin: '50% 100%'}}>
                {mode === 'num' ? <div style={{position: 'absolute', left: 24, top: 18, fontFamily: MONT, fontWeight: 900, fontSize: 54, letterSpacing: -2, ...(on ? GREEN_TEXT : {color: 'rgba(255,255,255,0.25)'})}}>{`0${i + 1}`}</div> : null}
                {mode === 'tick' && done ? <div style={{position: 'absolute', right: 20, top: 20}}><Check t={t} at={it.at + 0.25} size={52} /></div> : null}
                <div style={{translate: `0 ${Math.sin((t - it.at) * 1.8) * 6}px`, flex: 'none'}}><Icon name={it.icon} size={two ? 130 : 160} /></div>
                <div style={{fontFamily: TIGHT, fontWeight: 750, fontSize: two ? 48 : 42, color: W, textAlign: two ? 'left' : 'center', lineHeight: 1.12, letterSpacing: -0.6}}>{it.text}</div>
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
    );
  }
  if (mode === 'cards') {
    const gap = 34, cw = Math.min(360, (1780 - (n - 1) * gap) / n), x0 = (1920 - (n * cw + (n - 1) * gap)) / 2;
    return (
      <AbsoluteFill>
        <Title t={t} e={e} y={150} center size={50} />
        {e.items.map((it: any, i: number) => {
          const p = tween(t, it.at - 0.08, 0.6, EASE_OUT);
          const on = i === cur;
          return (
            <div key={i} style={{position: 'absolute', left: x0 + i * (cw + gap), top: 270, width: cw, height: 440, perspective: 1200}}>
              <div style={{width: '100%', height: '100%', borderRadius: 30, background: on ? 'linear-gradient(180deg, rgba(59,224,106,0.22), rgba(19,177,62,0.08))' : 'rgba(255,255,255,0.06)',
                border: `2px solid ${on ? 'rgba(59,224,106,0.75)' : 'rgba(255,255,255,0.12)'}`, boxShadow: on ? '0 0 60px rgba(59,224,106,0.25)' : 'none',
                display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 30, padding: 26,
                opacity: Math.min(1, p * 1.4), transform: `translateY(${(1 - p) * 120}px) rotateX(${(1 - p) * 55}deg)`, transformOrigin: '50% 100%'}}>
                <div style={{translate: `0 ${Math.sin((t - it.at) * 1.8) * 6}px`}}><Icon name={it.icon} size={170} /></div>
                <div style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 42, color: W, textAlign: 'center', lineHeight: 1.12, letterSpacing: -0.6}}>{it.text}</div>
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
    );
  }
  if (mode === 'inline') {
    const top = 540 - (n * 130 + 80) / 2 - 40;
    return (
      <AbsoluteFill>
        <Title t={t} e={e} x={420} y={top} />
        {e.items.map((it: any, i: number) => {
          const p = appear(t, it.at, 0.5);
          const dim = i < cur ? 0.45 : 1;
          return (
            <div key={i} style={{position: 'absolute', left: 400, top: top + 80 + i * 130, height: 120, display: 'flex', alignItems: 'center', gap: 34, opacity: dim}}>
              <div style={{width: 110, height: 110, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                {p > 0 ? <Enter3D t={t} at={it.at} from="left" float={i === cur ? 0.6 : 0}><Icon name={it.icon} size={100} /></Enter3D> : null}
              </div>
              <div style={{display: 'flex', columnGap: 18}}>
                {it.text.split(' ').map((w: string, j: number) => <SmallWord key={j} t={t} at={it.at + 0.08 + j * 0.08} text={w} size={i === cur ? 76 : 64} shadow={false} />)}
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
    );
  }
  if (mode === 'grid') {
    const tw = 700, th = 220, gx = 40, gy = 36, x0 = (1920 - 2 * tw - gx) / 2, y0 = 250;
    return (
      <AbsoluteFill>
        <Title t={t} e={e} y={150} center size={50} />
        {e.items.map((it: any, i: number) => {
          const p = pop(t, it.at - 0.05, 0.4);
          if (p <= 0) return null;
          return (
            <div key={i} style={{position: 'absolute', left: x0 + (i % 2) * (tw + gx), top: y0 + Math.floor(i / 2) * (th + gy), width: tw, height: th, borderRadius: 30,
              background: 'rgba(255,255,255,0.95)', display: 'flex', alignItems: 'center', gap: 30, padding: '0 40px', boxShadow: '0 30px 60px -30px rgba(0,0,0,0.7)',
              scale: `${p}`, opacity: Math.min(1, p * 2)}}>
              <Icon name={it.icon} size={140} />
              <div style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 50, color: INK_TEXT, lineHeight: 1.08, letterSpacing: -1}}>{it.text}</div>
            </div>
          );
        })}
      </AbsoluteFill>
    );
  }
  // focus: one at a time, big and centred, with the list building as small tags underneath
  const it = cur >= 0 ? e.items[cur] : null;
  return (
    <AbsoluteFill>
      <Title t={t} e={e} y={120} center size={48} />
      {it ? (
        <div key={cur} style={{position: 'absolute', left: 0, right: 0, top: 210, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20}}>
          <Enter3D t={t} at={it.at} from={cur % 2 ? 'right' : 'left'} float={0.6}><Icon name={it.icon} size={230} /></Enter3D>
          <div style={{display: 'flex', columnGap: 26}}>
            {it.text.split(' ').map((w: string, j: number) => {
              const p = appear(t, it.at + 0.1 + j * 0.09, 0.4);
              return <span key={j} style={{fontFamily: MONT, fontWeight: 900, fontSize: 96, letterSpacing: -3, color: W, whiteSpace: 'nowrap', ...riseIn(p, 30)}}>{w}</span>;
            })}
          </div>
        </div>
      ) : null}
      <div style={{position: 'absolute', left: 0, right: 0, top: 650, display: 'flex', justifyContent: 'center', gap: 18}}>
        {e.items.map((x: any, i: number) => {
          const p = appear(t, x.at, 0.4);
          return (
            <div key={i} style={{padding: '10px 22px 12px', borderRadius: 999, fontFamily: TIGHT, fontWeight: 650, fontSize: 30, whiteSpace: 'nowrap',
              background: i === cur ? G2 : 'rgba(255,255,255,0.08)', color: i === cur ? W : 'rgba(255,255,255,0.75)', border: `1px solid ${i === cur ? G1 : 'rgba(255,255,255,0.18)'}`, ...riseIn(p, 14)}}>{x.text}</div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// --- client 1 photo, full screen with a blurred fill ----------------------------------------------
const PhotoFull: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const k = tween(t, e.a, 0.55, EASE_OUT);
  const src = staticFile('landing/img/priya_crew_tall.jpg');
  const H = 720, Wd = Math.round((H * 840) / 1130);
  const bg = (
    <AbsoluteFill>
      <Media style={{position: 'absolute', inset: 0}}>
        <Img src={src} style={{width: 1920, height: 1080, objectFit: 'cover', filter: 'blur(46px) brightness(0.5) saturate(1.15)', scale: '1.15'}} />
      </Media>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 80% at 50% 40%, rgba(0,0,0,0), rgba(0,0,0,0.55))'}} />
    </AbsoluteFill>
  );
  const photo = (x: number, y: number, h = H, zoom = 1, frame = true) => {
    const w = Math.round((h * 840) / 1130);
    return (
      <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 26, overflow: 'hidden', boxShadow: '0 40px 90px -30px rgba(0,0,0,0.8)',
        border: frame ? '6px solid rgba(255,255,255,0.95)' : 'none', scale: `${lerp(k, 0.9, 1)}`, opacity: k}}>
        <Media style={{width: '100%', height: '100%'}}><Img src={src} style={{width: '100%', height: '100%', objectFit: 'cover', scale: `${zoom}`}} /></Media>
      </div>
    );
  };
  const pills = (x: number, y: number, align: 'flex-start' | 'flex-end', size = 44) => (
    <div style={{position: 'absolute', left: x, top: y, width: 640, display: 'flex', flexDirection: 'column', alignItems: align, gap: 22}}>
      {e.pills.map((it: any, i: number) => <Pill key={i} t={t} at={it.at} icon={it.icon} text={it.text} size={size} cross={it.cross} />)}
    </div>
  );
  if (mode === 'center') {
    const x = (1920 - Wd) / 2;
    return (
      <AbsoluteFill style={{opacity: k}}>
        {bg}
        {photo(x, 50)}
        <div style={{position: 'absolute', right: 1920 - x + 60, top: 300, display: 'flex', justifyContent: 'flex-end'}}><Block t={t} at={e.a + 0.3} name={e.tag} role={e.role} size={64} align="flex-end" /></div>
        {pills(x + Wd + 60, 260, 'flex-start')}
      </AbsoluteFill>
    );
  }
  if (mode === 'side') {
    const wd2 = Math.round((740 * 840) / 1130);
    return (
      <AbsoluteFill style={{opacity: k}}>
        {bg}
        {photo(250, 40, 740)}
        <div style={{position: 'absolute', left: 250 + wd2 + 110, top: 150, display: 'flex', flexDirection: 'column', gap: 26}}>
          <SmallText t={t} at={e.a + 0.2} text={e.tag} size={44} color="rgba(255,255,255,0.75)" />
          <BigGreen t={t} at={e.a + 0.35} text={e.role} size={140} />
          {e.pills.map((it: any, i: number) => {
            const p = appear(t, it.at, 0.45);
            return (
              <div key={i} style={{display: 'flex', alignItems: 'center', gap: 26, marginTop: i ? 0 : 26, ...riseIn(p, 24)}}>
                <div style={{position: 'relative'}}><Icon name={it.icon} size={84} />{it.cross ? <Icon name="cross" size={44} style={{position: 'absolute', right: -12, bottom: -8}} /> : null}</div>
                <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 56, color: W, letterSpacing: -1, whiteSpace: 'nowrap'}}>{it.text}</span>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    );
  }
  if (mode === 'kenburns') {
    const x = (1920 - Wd) / 2;
    const z = lerp(clamp01((t - e.a) / (e.b - e.a)), 1.0, 1.1);
    return (
      <AbsoluteFill style={{opacity: k}}>
        {bg}
        {photo(x, 50, H, z, false)}
        <div style={{position: 'absolute', left: x + 26, top: 76}}><Block t={t} at={e.a + 0.3} name={e.tag} role={e.role} size={48} /></div>
        <div style={{position: 'absolute', right: 1920 - x + 50, top: 330}}><Pill t={t} at={e.pills[0].at} icon={e.pills[0].icon} text={e.pills[0].text} size={44} /></div>
        <div style={{position: 'absolute', left: x + Wd + 50, top: 430}}><Pill t={t} at={e.pills[1].at} icon={e.pills[1].icon} text={e.pills[1].text} size={44} cross={e.pills[1].cross} /></div>
      </AbsoluteFill>
    );
  }
  // polaroid: white print frame with a handwritten caption
  const pw = 520, ph = Math.round((pw * 1130) / 840) - 140;
  const x = 1920 - 230 - pw - 44;
  return (
    <AbsoluteFill style={{opacity: k}}>
      {bg}
      <div style={{position: 'absolute', left: x, top: 40, padding: '22px 22px 0', background: '#FAFAF7', borderRadius: 10, boxShadow: '0 50px 100px -30px rgba(0,0,0,0.85)',
        scale: `${lerp(k, 0.88, 1)}`, translate: `0 ${(1 - k) * 40}px`}}>
        <Media><Img src={src} style={{width: pw, height: ph, objectFit: 'cover', objectPosition: '50% 30%', display: 'block'}} /></Media>
        <div style={{height: 110, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: HAND, fontWeight: 700, fontSize: 60, color: '#1C2B22', opacity: appear(t, e.a + 0.4)}}>Client 1 · Cabin crew</div>
      </div>
      {pills(230, 300, 'flex-start', 46)}
    </AbsoluteFill>
  );
};

// --- client 2 ---------------------------------------------------------------------------------------
const Client2Opt: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const c = tween(t, e.at1, 1.0, EASE_OUT);
  const kg = t < e.at1 ? e.w0 : Math.round(lerp(c, e.w0, e.w1));
  if (mode === 'profile') {
    const p = appear(t, e.a + 0.05, 0.5);
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 200, top: 130, width: 640, padding: '40px 44px', borderRadius: 34, background: 'rgba(255,255,255,0.96)', boxShadow: '0 50px 100px -40px rgba(0,0,0,0.8)',
          ...riseIn(p, 40), display: 'flex', flexDirection: 'column', gap: 22}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
            <div style={{width: 150, height: 150, borderRadius: '50%', background: 'linear-gradient(180deg, #E9FBEF, #C8F2D5)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Icon name="woman" size={120} /></div>
            <div>
              <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 64, letterSpacing: -2, color: INK_TEXT}}>Client 2</div>
              <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 32, color: 'rgba(14,17,15,0.55)'}}>{e.note}</div>
            </div>
          </div>
          <div style={{height: 2, background: 'rgba(14,17,15,0.08)'}} />
          {e.items.map((it: any, i: number) => (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, ...riseIn(appear(t, it.at), 16)}}>
              <Icon name={it.icon} size={64} />
              <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 46, color: INK_TEXT, letterSpacing: -0.8}}>{it.text}</span>
            </div>
          ))}
        </div>
        <KgStat t={t} e={{...e, who: ''}} x={1080} />
      </AbsoluteFill>
    );
  }
  if (mode === 'chart') {
    const X0 = 760, X1 = 1700, Y0 = 210, Y1 = 640;
    const yOf = (w: number) => lerp((w - 76) / (88 - 76), Y1, Y0);
    const pts = [[0, 85], [0.2, 84.6], [0.35, 83.4], [0.5, 82.6], [0.68, 81.1], [0.84, 80.2], [1, 79]].map(([f, w]) => [lerp(f, X0, X1), yOf(w)]);
    const d = pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
    const draw = tween(t, e.at0, e.at1 + 0.6 - e.at0, EASE_OUT);
    const len = 1100;
    const ax = appear(t, e.a + 0.2, 0.5);
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 150, top: 150, display: 'flex', flexDirection: 'column', gap: 20}}>
          <Block t={t} at={e.a + 0.1} name="Client 2" role="" size={60} />
          {e.items.map((it: any, i: number) => (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 18, ...riseIn(appear(t, it.at), 16)}}>
              <Icon name={it.icon} size={56} />
              <span style={{fontFamily: TIGHT, fontWeight: 650, fontSize: 40, color: W}}>{it.text}</span>
            </div>
          ))}
        </div>
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: ax}}>
          {[0, 1, 2, 3].map((m) => <line key={m} x1={lerp(m / 3, X0, X1)} y1={Y0 - 20} x2={lerp(m / 3, X0, X1)} y2={Y1 + 10} stroke="rgba(255,255,255,0.08)" strokeWidth={2} />)}
          <line x1={X0} y1={Y1 + 10} x2={X1} y2={Y1 + 10} stroke="rgba(255,255,255,0.25)" strokeWidth={2} />
          <path d={d} fill="none" stroke={G1} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} style={{filter: 'drop-shadow(0 0 14px rgba(59,224,106,0.7))'}} />
          {draw > 0.98 ? <circle cx={X1} cy={pts[6][1]} r={16} fill={W} stroke={G1} strokeWidth={7} /> : null}
          {t > e.at0 ? <circle cx={X0} cy={pts[0][1]} r={12} fill="rgba(255,255,255,0.7)" /> : null}
        </svg>
        {['Start', 'Month 1', 'Month 2', 'Month 3'].map((m, i) => (
          <div key={m} style={{position: 'absolute', left: lerp(i / 3, X0, X1) - 100, width: 200, top: Y1 + 24, textAlign: 'center', fontFamily: TIGHT, fontWeight: 600, fontSize: 28, color: 'rgba(255,255,255,0.55)', opacity: ax}}>{m}</div>
        ))}
        <div style={{position: 'absolute', left: X0 - 20, top: pts[0][1] - 110, fontFamily: TIGHT, fontWeight: 800, fontSize: 64, color: 'rgba(255,255,255,0.75)', ...riseIn(appear(t, e.at0), 20)}}>{e.w0} kg</div>
        {t > e.at1 - 0.05 ? <div style={{position: 'absolute', left: X1 - 380, top: 120}}><BigGreen t={t} at={e.at1} text={`${kg} kg`} size={150} /></div> : null}
      </AbsoluteFill>
    );
  }
  if (mode === 'dial') {
    const cx = 1340, cy = 470, R = 280;
    const w = t < e.at0 ? 88 : t < e.at1 ? e.w0 : lerp(c, e.w0, e.w1);
    const ang = (w0: number) => lerp((w0 - 76) / (88 - 76), -120, 120);
    const a = t < e.at0 ? lerp(appear(t, e.a + 0.2, 0.8), -120, ang(e.w0)) : ang(w);
    const arc = (a0: number, a1: number, r: number) => {
      const p0 = [cx + r * Math.sin((a0 * Math.PI) / 180), cy - r * Math.cos((a0 * Math.PI) / 180)], p1 = [cx + r * Math.sin((a1 * Math.PI) / 180), cy - r * Math.cos((a1 * Math.PI) / 180)];
      return `M${p0[0]} ${p0[1]} A${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${p1[0]} ${p1[1]}`;
    };
    const ap = appear(t, e.a + 0.1, 0.5);
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 170, top: 200, display: 'flex', flexDirection: 'column', gap: 26}}>
          <Block t={t} at={e.a + 0.1} name="Client 2" role="" size={64} />
          {e.items.map((it: any, i: number) => (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, ...riseIn(appear(t, it.at), 16)}}>
              <Icon name={it.icon} size={70} />
              <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 50, color: W, letterSpacing: -0.8}}>{it.text}</span>
            </div>
          ))}
        </div>
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: ap}}>
          <path d={arc(-120, 120, R)} fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth={34} strokeLinecap="round" />
          <path d={arc(-120, a, R)} fill="none" stroke={G1} strokeWidth={34} strokeLinecap="round" style={{filter: 'drop-shadow(0 0 16px rgba(59,224,106,0.6))'}} />
          {Array.from({length: 13}, (_, i) => {
            const aa = ((lerp(i / 12, -120, 120)) * Math.PI) / 180;
            return <line key={i} x1={cx + (R - 46) * Math.sin(aa)} y1={cy - (R - 46) * Math.cos(aa)} x2={cx + (R - 62) * Math.sin(aa)} y2={cy - (R - 62) * Math.cos(aa)} stroke="rgba(255,255,255,0.35)" strokeWidth={3} />;
          })}
        </svg>
        <div style={{position: 'absolute', left: cx - 260, width: 520, top: cy - 90, textAlign: 'center', opacity: ap}}>
          <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 150, letterSpacing: -5, lineHeight: 1, ...(t > e.at1 ? GREEN_TEXT : {color: W}), filter: t > e.at1 ? GLOW : undefined}}>{t < e.at0 ? '' : `${Math.round(w)}`}<span style={{fontSize: 70}}>{t < e.at0 ? '' : ' kg'}</span></div>
          <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 40, color: 'rgba(255,255,255,0.7)', marginTop: 14, opacity: appear(t, e.noteAt)}}>{e.note}</div>
        </div>
      </AbsoluteFill>
    );
  }
  // clean: same build as client 1, the profile as plain text rows
  const p = pop(t, e.a + 0.05);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 210, top: 150, display: 'flex', flexDirection: 'column', gap: 30}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 34}}>
          <div style={{width: 200, height: 200, borderRadius: '50%', padding: 6, background: `linear-gradient(180deg, ${G1}, ${G2})`, scale: `${Math.max(0.01, p)}`}}>
            <div style={{width: '100%', height: '100%', borderRadius: '50%', background: '#0C1A11', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Icon name="woman" size={150} /></div>
          </div>
          <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 84, letterSpacing: -3, color: W, ...riseIn(appear(t, e.a + 0.15), 20)}}>Client 2</div>
        </div>
        {e.items.map((it: any, i: number) => (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 24, ...riseIn(appear(t, it.at), 18)}}>
            <div style={{width: 16, height: 16, borderRadius: 99, background: G1, boxShadow: `0 0 16px ${G1}`}} />
            <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 58, color: W, letterSpacing: -1}}>{it.text}</span>
          </div>
        ))}
      </div>
      <KgStat t={t} e={{...e, who: ''}} x={1130} />
    </AbsoluteFill>
  );
};

// --- client 1 photo, minimal (v2) ----------------------------------------------------------------------
const CREW = 'landing/img/priya_crew_tall.jpg';
const crewImg = (style: React.CSSProperties, src: string = CREW) => <Media style={{width: '100%', height: '100%'}}><Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block', ...style}} /></Media>;
const Label: React.FC<{t: number; at: number; tag: string; role: string; align?: 'flex-start' | 'flex-end'; size?: number; ink?: boolean}> = ({t, at, tag, role, align = 'flex-start', size = 104, ink}) => {
  const a = appear(t, at, 0.5), b = appear(t, at + 0.18, 0.6), ln = tween(t, at + 0.1, 0.6, EASE_OUT);
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: align, gap: 14}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16, ...riseIn(a, 18)}}>
        <div style={{width: 64 * ln, height: 4, borderRadius: 4, background: G1, boxShadow: `0 0 12px ${G1}`}} />
        <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 34, letterSpacing: 7, textTransform: 'uppercase', color: G1}}>{tag}</span>
      </div>
      <span style={{fontFamily: MONT, fontWeight: 800, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 1, whiteSpace: 'nowrap', color: ink ? INK_TEXT : W, ...riseIn(b, 30)}}>{role}</span>
    </div>
  );
};
const PhotoMin: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const k = tween(t, e.a, 0.6, EASE_OUT);
  const out = e.chain ? 1 : 1 - tween(t, e.b - 0.25, 0.25, EASE_IN);
  const life = clamp01((t - e.a) / (e.b - e.a));
  const SRC = e.img && e.img !== 'priya_crew' ? `landing/img/${e.img}_tall.jpg` : CREW;
  const ratio = e.ratio ?? 840 / 1130;
  const crewImgS = (st: React.CSSProperties) => crewImg(st, SRC);
  const blurBg = (bright: number) => (
    <AbsoluteFill>
      <div style={{position: 'absolute', inset: 0}}>{crewImgS({filter: `blur(60px) brightness(${bright}) saturate(0.9)`, scale: '1.2'})}</div>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 75% at 50% 45%, rgba(0,0,0,0) 30%, rgba(0,0,0,0.6))'}} />
    </AbsoluteFill>
  );
  if (mode === 'bleed') {
    // the photo fills the full height, its own blur fills the sides; the label sits in the left margin
    const h = 1080, w = Math.round(h * ratio), x = 1920 - 170 - w;
    return (
      <AbsoluteFill style={{opacity: out}}>
        {blurBg(0.42)}
        <div style={{position: 'absolute', left: x, top: 0, width: w, height: h, overflow: 'hidden', opacity: k, boxShadow: '0 0 120px rgba(0,0,0,0.7)'}}>
          {crewImgS({scale: `${lerp(life, 1.08, 1.0)}`})}
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0) 62%, rgba(0,0,0,0.55))'}} />
        </div>
        <div style={{position: 'absolute', left: 150, top: 380}}><Label t={t} at={e.a + 0.25} tag={e.tag} role={e.role} size={110} /></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'split') {
    // editorial split: deep black on the left with the label, the photo full height on the right, feathered in
    const h = 1080, w = Math.round(h * ratio) + 40;
    return (
      <AbsoluteFill style={{opacity: out, background: '#040806'}}>
        <AbsoluteFill style={{background: 'radial-gradient(circle 700px at 25% 45%, rgba(59,224,106,0.10), rgba(0,0,0,0))'}} />
        <div style={{position: 'absolute', right: 0, top: 0, width: w, height: h, opacity: k, translate: `${(1 - k) * 80}px 0`,
          maskImage: 'linear-gradient(90deg, transparent 0%, #000 22%)', WebkitMaskImage: 'linear-gradient(90deg, transparent 0%, #000 22%)'}}>
          {crewImgS({scale: `${lerp(life, 1.06, 1.0)}`})}
        </div>
        <div style={{position: 'absolute', left: 190, top: 390}}><Label t={t} at={e.a + 0.2} tag={e.tag} role={e.role} size={128} /></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'frame') {
    // a large print in the middle of its own blur, the label in frosted glass on the photo
    const h = 740, w = Math.round(h * ratio), x = (1920 - w) / 2;
    const g = appear(t, e.a + 0.35, 0.5);
    return (
      <AbsoluteFill style={{opacity: out}}>
        {blurBg(0.55)}
        <div style={{position: 'absolute', left: x, top: 36, width: w, height: h, borderRadius: 30, overflow: 'hidden', opacity: k, scale: `${lerp(k, 0.94, 1)}`,
          boxShadow: '0 60px 120px -40px rgba(0,0,0,0.9), 0 0 0 2px rgba(255,255,255,0.35)'}}>
          {crewImgS({scale: `${lerp(life, 1.06, 1.0)}`})}
        </div>
        <div style={{position: 'absolute', right: 1920 - x + 50, top: 320, padding: '26px 34px 30px', borderRadius: 26, background: 'rgba(255,255,255,0.10)', backdropFilter: 'blur(20px)',
          border: '1.5px solid rgba(255,255,255,0.28)', boxShadow: '0 30px 60px -30px rgba(0,0,0,0.7)', ...riseIn(g, 20)}}>
          <Label t={t} at={e.a + 0.4} tag={e.tag} role={e.role} size={70} />
        </div>
      </AbsoluteFill>
    );
  }
  // glow: the dark grid screen used for the stats, the photo with a soft green light around it
  const h = 760, w = Math.round(h * ratio), x = 1920 - 260 - w;
  return (
    <Dark t={t} a={e.a}>
      <AbsoluteFill style={{opacity: out}}>
        <div style={{position: 'absolute', left: x - 90, top: 20 - 90 + 10, width: w + 180, height: h + 180, borderRadius: 80, background: 'radial-gradient(ellipse, rgba(59,224,106,0.30), rgba(59,224,106,0) 70%)', opacity: k}} />
        <div style={{position: 'absolute', left: x, top: 30, width: w, height: h, borderRadius: 30, overflow: 'hidden', opacity: k, scale: `${lerp(k, 0.92, 1)}`,
          boxShadow: `0 0 0 3px ${G1}, 0 0 50px rgba(59,224,106,0.45), 0 50px 100px -40px rgba(0,0,0,0.9)`}}>
          {crewImgS({scale: `${lerp(life, 1.06, 1.0)}`})}
        </div>
        <div style={{position: 'absolute', left: 230, top: 340}}><Label t={t} at={e.a + 0.25} tag={e.tag} role={e.role} size={120} /></div>
      </AbsoluteFill>
    </Dark>
  );
};

// --- client 2 weight graph (v2) -----------------------------------------------------------------------
const WEEKS = [85, 84.8, 84.2, 83.9, 83.1, 82.8, 82.1, 81.6, 81.2, 80.6, 80.1, 79.6, 79];
const catmull = (p: number[][], n = 16) => {
  const out: number[][] = [];
  for (let i = 0; i < p.length - 1; i++) {
    const p0 = p[Math.max(0, i - 1)], p1 = p[i], p2 = p[i + 1], p3 = p[Math.min(p.length - 1, i + 2)];
    for (let j = 0; j < n; j++) {
      const u = j / n, u2 = u * u, u3 = u2 * u;
      out.push([0, 1].map((k) => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u3)));
    }
  }
  out.push(p[p.length - 1]);
  return out;
};
const Client2Graph: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const big = mode === 'big';
  const X0 = big ? 200 : 330, X1 = big ? 1720 : 1590;
  const Y0 = big ? 600 : 400, Y1 = big ? 880 : 800;
  const yOf = (w: number) => lerp((w - e.w1) / (e.w0 - e.w1), Y1, Y0);
  const pts = WEEKS.map((w, i) => [lerp(i / (WEEKS.length - 1), X0, X1), yOf(w)]);
  const curve = catmull(pts);
  const g0 = e.a + 0.6;
  const draw = tween(t, g0, e.at1 + 0.7 - g0, EASE_IN_OUT);
  const nShow = Math.max(1, Math.round(draw * (curve.length - 1)) + 1);
  const shown = curve.slice(0, nShow);
  const head = shown[shown.length - 1];
  const dPath = shown.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
  const area = `${dPath} L${head[0].toFixed(1)} ${Y1 + 70} L${X0} ${Y1 + 70} Z`;
  const kgNow = lerp(clamp01((Y1 - head[1]) / (Y1 - Y0)), e.w1, e.w0);
  const done = draw > 0.995;
  const ax = appear(t, e.a + 0.15, 0.6);
  const tp = appear(t, e.a + 0.05, 0.5);
  const pulse = done ? (t - (e.at1 + 0.6)) % 1.2 / 1.2 : 0;
  const started = t > g0 - 0.05;
  const title = (
    <div style={{position: 'absolute', left: 0, right: 0, top: big ? 80 : 160, display: 'flex', justifyContent: 'center', ...riseIn(tp, 20)}}>
      <div style={{padding: '10px 30px 14px', borderRadius: 18, background: `linear-gradient(180deg, ${G1}, ${G2})`, fontFamily: MONT, fontWeight: 900, fontSize: 56, letterSpacing: -1.5, color: '#041008', boxShadow: '0 0 40px rgba(59,224,106,0.35)'}}>Client 2</div>
    </div>
  );
  const glowLine = (w: number) => (
    <>
      <path d={dPath} fill="none" stroke={G1} strokeWidth={w * 3.2} strokeOpacity={0.18} strokeLinecap="round" strokeLinejoin="round" style={{filter: 'blur(10px)'}} />
      <path d={dPath} fill="none" stroke={G1} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" style={{filter: 'drop-shadow(0 0 10px rgba(59,224,106,0.9))'}} />
    </>
  );
  const defs = (
    <defs>
      <linearGradient id="c2fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={G1} stopOpacity={0.32} /><stop offset="1" stopColor={G1} stopOpacity={0} /></linearGradient>
    </defs>
  );
  const endLabel = (x: number, y: number, txt: string, green: boolean, p: number, right = false) => (
    <div style={{position: 'absolute', left: right ? x + 40 : x - 200, width: 400, top: right ? y - 58 : y - 118, textAlign: right ? 'left' : 'center', fontFamily: MONT, fontWeight: 900, fontSize: green ? 84 : 64, letterSpacing: -2,
      ...(green ? {...GREEN_TEXT, filter: GLOW} : {color: 'rgba(255,255,255,0.8)'}), ...riseIn(p, 20)}}>{txt}</div>
  );
  if (mode === 'glow') {
    // smooth glowing line with a soft green fill; a bright head carries the live weight down the curve
    return (
      <AbsoluteFill>
        {title}
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          {defs}
          <g opacity={ax}>
            {[0, 1, 2, 3].map((m) => <line key={m} x1={lerp(m / 3, X0, X1)} y1={Y0 - 60} x2={lerp(m / 3, X0, X1)} y2={Y1 + 70} stroke="rgba(255,255,255,0.07)" strokeWidth={2} strokeDasharray="4 10" />)}
            <line x1={X0} y1={Y1 + 70} x2={X1} y2={Y1 + 70} stroke="rgba(255,255,255,0.16)" strokeWidth={2} />
          </g>
          {started ? <path d={area} fill="url(#c2fill)" /> : null}
          {started ? glowLine(8) : null}
          {started ? <circle cx={head[0]} cy={head[1]} r={done ? 14 : 12} fill={W} style={{filter: `drop-shadow(0 0 14px ${G1}) drop-shadow(0 0 30px ${G1})`}} /> : null}
          {done ? <circle cx={head[0]} cy={head[1]} r={14 + pulse * 40} fill="none" stroke={G1} strokeWidth={3} strokeOpacity={1 - pulse} /> : null}
        </svg>
        {['Start', 'Month 1', 'Month 2', 'Month 3'].map((m, i) => (
          <div key={m} style={{position: 'absolute', left: lerp(i / 3, X0, X1) - 100, width: 200, top: Y1 + 86, textAlign: 'center', fontFamily: TIGHT, fontWeight: 600, fontSize: 28, color: 'rgba(255,255,255,0.5)', opacity: ax}}>{m}</div>
        ))}
        {started ? endLabel(X0, pts[0][1], `${e.w0} kg`, false, appear(t, g0 - 0.1)) : null}
        {started && !done ? <div style={{position: 'absolute', left: head[0] - 90, width: 180, top: head[1] - 82, textAlign: 'center', fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: W}}>{kgNow.toFixed(1)}</div> : null}
        {done ? endLabel(X1, pts[pts.length - 1][1], `${e.w1} kg`, true, appear(t, e.at1 + 0.6, 0.4), true) : null}
      </AbsoluteFill>
    );
  }
  if (mode === 'nodes') {
    // network style: each week is a glowing node that pops in and links to the last, over a faint dot field
    const field = Array.from({length: 17 * 7}, (_, i) => [lerp((i % 17) / 16, X0 - 40, X1 + 40), lerp(Math.floor(i / 17) / 6, Y0 - 80, Y1 + 70)]);
    const at = (i: number) => lerp(i / (WEEKS.length - 1), e.at0 - 0.1, e.at1 + 0.5);
    return (
      <AbsoluteFill>
        {title}
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          {field.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={2.6} fill="rgba(255,255,255,0.16)" opacity={ax} />)}
          {pts.slice(1).map(([x, y], i) => {
            const p = tween(t, at(i + 1) - 0.12, 0.2, EASE_OUT);
            if (p <= 0) return null;
            const [x0, y0] = pts[i];
            return <line key={i} x1={x0} y1={y0} x2={lerp(p, x0, x)} y2={lerp(p, y0, y)} stroke={G1} strokeWidth={4} strokeLinecap="round" style={{filter: 'drop-shadow(0 0 8px rgba(59,224,106,0.9))'}} />;
          })}
          {pts.map(([x, y], i) => {
            const p = pop(t, at(i), 0.3);
            if (p <= 0) return null;
            const last = i === pts.length - 1, first = i === 0;
            const r = last ? 18 : first ? 13 : 9;
            return (
              <g key={i}>
                <line x1={x} y1={y} x2={x} y2={Y1 + 70} stroke={G1} strokeOpacity={0.12 * Math.min(1, p)} strokeWidth={2} />
                <circle cx={x} cy={y} r={r * p} fill={last ? W : G1} style={{filter: `drop-shadow(0 0 ${last ? 20 : 12}px ${G1})`}} />
              </g>
            );
          })}
          {done ? <circle cx={pts[pts.length - 1][0]} cy={pts[pts.length - 1][1]} r={18 + pulse * 44} fill="none" stroke={G1} strokeWidth={3} strokeOpacity={1 - pulse} /> : null}
        </svg>
        {started ? endLabel(X0, pts[0][1], `${e.w0} kg`, false, appear(t, g0 - 0.1)) : null}
        {done ? endLabel(X1, pts[pts.length - 1][1], `${e.w1} kg`, true, appear(t, e.at1 + 0.55, 0.4), true) : null}
        <div style={{position: 'absolute', left: X1 - 300, width: 300, top: Y1 + 92, textAlign: 'right', fontFamily: TIGHT, fontWeight: 600, fontSize: 30, color: 'rgba(255,255,255,0.55)', opacity: appear(t, e.noteAt)}}>{e.note}</div>
      </AbsoluteFill>
    );
  }
  if (mode === 'steps') {
    // weekly bars that shrink as the weight drops, the trend line glowing over the bar tops
    const bw = 54;
    return (
      <AbsoluteFill>
        {title}
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          {defs}
          {pts.map(([x, y], i) => {
            const p = tween(t, lerp(i / (WEEKS.length - 1), g0, e.at1 + 0.5) - 0.1, 0.35, EASE_OUT);
            const top = lerp(p, Y1 + 70, y + 26);
            return <rect key={i} x={x - bw / 2} y={top} width={bw} height={Y1 + 70 - top} rx={14} fill={i === pts.length - 1 ? 'rgba(59,224,106,0.55)' : 'rgba(59,224,106,0.16)'} stroke="rgba(59,224,106,0.35)" strokeWidth={1.5} opacity={ax} />;
          })}
          {started ? glowLine(6) : null}
          {started ? <circle cx={head[0]} cy={head[1]} r={12} fill={W} style={{filter: `drop-shadow(0 0 14px ${G1})`}} /> : null}
        </svg>
        {started ? endLabel(X0, pts[0][1], `${e.w0} kg`, false, appear(t, g0 - 0.1)) : null}
        {done ? endLabel(X1, pts[pts.length - 1][1], `${e.w1} kg`, true, appear(t, e.at1 + 0.6, 0.4), true) : null}
      </AbsoluteFill>
    );
  }
  // big: the live weight huge in the middle, a wide glowing curve sweeping down underneath it
  const shownKg = !started ? e.w0 : done ? e.w1 : kgNow;
  const np = appear(t, e.a + 0.2, 0.6);
  return (
    <AbsoluteFill>
      {title}
      <div style={{position: 'absolute', left: 0, right: 0, top: 230, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 18, ...riseIn(np, 30)}}>
        <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 250, letterSpacing: -10, lineHeight: 1, ...(done ? GREEN_TEXT : {color: W}), filter: done ? GLOW : undefined, fontVariantNumeric: 'tabular-nums'}}>{Math.round(shownKg)}</span>
        <span style={{fontFamily: MONT, fontWeight: 800, fontSize: 90, color: done ? G1 : 'rgba(255,255,255,0.7)'}}>kg</span>
      </div>
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
        {defs}
        <line x1={X0} y1={Y1 + 70} x2={X1} y2={Y1 + 70} stroke="rgba(255,255,255,0.14)" strokeWidth={2} opacity={ax} />
        {started ? <path d={area} fill="url(#c2fill)" /> : null}
        {started ? glowLine(7) : null}
        {started ? <circle cx={head[0]} cy={head[1]} r={13} fill={W} style={{filter: `drop-shadow(0 0 14px ${G1}) drop-shadow(0 0 28px ${G1})`}} /> : null}
      </svg>
      <div style={{position: 'absolute', left: X0, top: Y0 - 70, fontFamily: TIGHT, fontWeight: 700, fontSize: 34, color: 'rgba(255,255,255,0.6)', opacity: started ? 1 : 0}}>{e.w0} kg</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 490, textAlign: 'center', fontFamily: TIGHT, fontWeight: 600, fontSize: 40, color: 'rgba(255,255,255,0.7)', opacity: appear(t, e.noteAt)}}>{e.note}</div>
    </AbsoluteFill>
  );
};

// --- 1:00-2:00 options ------------------------------------------------------------------------------
// testimonial block: label (36) + 30 + call (TST_CARD) + 40 + one subtitle line (~64), centred on the 1080 frame
const TST_CARD = 620, TST_TOP = Math.round((1080 - (36 + 30 + TST_CARD + 40 + 64)) / 2), TST_CAP = TST_TOP + 36 + 30 + TST_CARD + 40;
// ₹99 screen: line + price, then the plain subtitle, centred together
const PRICE_TOP = 370, PRICE_CAP = 830;
const TVideo: React.FC<{t: number; e: Ev; size: number; style?: React.CSSProperties}> = ({t, e, size, style}) => {
  const layer = useContext(LayerCtx);
  if (layer === 'gfx') return null;
  return (
    <>
      {e.segs.map((s: any, i: number) => {
        const start = i === 0 ? e.a : s.at;
        return (
          <Sequence key={i} from={Math.round(start * FPS)} durationInFrames={Math.round((i + 1 < e.segs.length ? e.segs[i + 1].at - start : e.b + 0.3 - start) * FPS)} layout="none">
            <OffthreadVideo src={staticFile('landing/testimonial.mp4')} startFrom={Math.round((s.from - (s.at - start)) * FPS)} muted style={{width: size, height: size, objectFit: 'cover', display: 'block', ...style}} />
          </Sequence>
        );
      })}
    </>
  );
};
const TestimonialOpt: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const k = tween(t, e.a, 0.6, EASE_OUT);
  const S = 700, x = (1920 - S) / 2, y = 50;
  const card = (frame: React.CSSProperties) => (
    <div style={{position: 'absolute', left: x, top: y, width: S, height: S, borderRadius: 34, overflow: 'hidden', opacity: k, scale: `${lerp(k, 0.92, 1)}`, ...frame}}>
      <Media style={{width: (frame.width as number) ?? S, height: (frame.height as number) ?? S, background: '#000'}}><TVideo t={t} e={e} size={(frame.width as number) ?? S} /></Media>
    </div>
  );
  const tag = (txt: string, p: number) => (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: 12, padding: '10px 22px 12px', borderRadius: 999, background: 'rgba(8,14,10,0.72)', border: '1.5px solid rgba(255,255,255,0.18)', ...riseIn(p, 14)}}>
      <div style={{width: 12, height: 12, borderRadius: 99, background: G1, boxShadow: `0 0 12px ${G1}`}} />
      <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 28, letterSpacing: 4, textTransform: 'uppercase', color: W}}>{txt}</span>
    </div>
  );
  if (mode === 'full') {
    // the call fills the whole screen like B-roll: the iPad screen in the square recording, cropped to 16:9
    return (
      <AbsoluteFill style={{background: '#000'}}>
        <Media style={{position: 'absolute', inset: 0, overflow: 'hidden', opacity: k}}>
          <div style={{position: 'absolute', left: 0, top: Math.round(540 - 0.47 * 1920), scale: `${lerp(clamp01((t - e.a) / (e.b - e.a)), 1.0, 1.04)}`}}><TVideo t={t} e={e} size={1920} /></div>
        </Media>
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 62%, rgba(0,0,0,0.5))'}} />
      </AbsoluteFill>
    );
  }
  if (mode === 'center') {
    // just the call, big and centred, a thin white edge
    return <Dark t={t} a={e.a}>{card({boxShadow: '0 50px 100px -40px rgba(0,0,0,0.9), 0 0 0 3px rgba(255,255,255,0.85)'})}</Dark>;
  }
  if (mode === 'blur') {
    // the call fills the background, blurred; the sharp call sits on top in the middle
    return (
      <AbsoluteFill style={{background: '#000'}}>
        <Media style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>
          <div style={{position: 'absolute', left: 0, top: -420, filter: 'blur(50px) brightness(0.45) saturate(1.1)', opacity: k}}><TVideo t={t} e={e} size={1920} /></div>
        </Media>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 80% at 50% 40%, rgba(0,0,0,0), rgba(0,0,0,0.6))'}} />
        {card({boxShadow: '0 60px 120px -40px rgba(0,0,0,0.95)'})}
      </AbsoluteFill>
    );
  }
  if (mode === 'label') {
    // centred call with a small frosted label on its top edge
    return (
      <Dark t={t} a={e.a}>
        {card({boxShadow: '0 50px 100px -40px rgba(0,0,0,0.9), 0 0 0 2px rgba(255,255,255,0.3)'})}
        <div style={{position: 'absolute', left: x + 28, top: y + 28}}><Media>{tag('Client call', appear(t, e.a + 0.35))}</Media></div>
      </Dark>
    );
  }
  // glow: label, green-lit call and the plain subtitle form one block, centred on the screen
  const GS = TST_CARD, gx = (1920 - GS) / 2, gy = TST_TOP + 36 + 30;
  return (
    <Dark t={t} a={e.a}>
      <div style={{position: 'absolute', left: gx - 90, top: gy - 90, width: GS + 180, height: GS + 180, borderRadius: 100, background: 'radial-gradient(ellipse, rgba(59,224,106,0.28), rgba(59,224,106,0) 70%)', opacity: k}} />
      {card({left: gx, top: gy, width: GS, height: GS, boxShadow: `0 0 0 3px ${G1}, 0 0 50px rgba(59,224,106,0.45), 0 50px 100px -40px rgba(0,0,0,0.9)`})}
      <div style={{position: 'absolute', left: 0, right: 0, top: TST_TOP, display: 'flex', justifyContent: 'center', ...riseIn(appear(t, e.a + 0.3), 14)}}>
        <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 30, lineHeight: '36px', letterSpacing: 8, textTransform: 'uppercase', color: G1}}>Client testimonial</span>
      </div>
    </Dark>
  );
};

// a phone showing the PeakX booking page, which scrolls a little
const PhoneBooking: React.FC<{t: number; at: number; h?: number}> = ({t, at, h = 860}) => {
  const w = Math.round(h * 0.49), bz = Math.round(h * 0.016), sw = w - 2 * bz, sh = h - 2 * bz;
  const ih = Math.round((sw * 824) / 400);
  const sc = tween(t, at + 0.7, 2.4, EASE_IN_OUT) * Math.max(0, ih - sh) * 0.6;
  return (
    <div style={{width: w, height: h, borderRadius: h * 0.075, background: '#0B0D0C', padding: bz, boxShadow: '0 60px 120px -40px rgba(0,0,0,0.95), 0 0 0 2px rgba(255,255,255,0.16), inset 0 0 0 2px rgba(255,255,255,0.06)', position: 'relative'}}>
      <div style={{width: sw, height: sh, borderRadius: h * 0.062, overflow: 'hidden', position: 'relative', background: '#050505'}}>
        <Media><Img src={staticFile('landing/img/booking.png')} style={{width: sw, height: ih, display: 'block', translate: `0 ${-sc}px`}} /></Media>
        <div style={{position: 'absolute', left: (sw - sw * 0.3) / 2, top: sh * 0.012, width: sw * 0.3, height: sh * 0.034, borderRadius: 99, background: '#000'}} />
      </div>
    </div>
  );
};
const PriceOpt: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const k = tween(t, e.a, 0.7, EASE_OUT);
  const phoneIn = (style: React.CSSProperties, h?: number) => (
    <div style={{position: 'absolute', opacity: Math.min(1, k * 1.5), translate: `0 ${(1 - k) * 260}px`, ...style}}><PhoneBooking t={t} at={e.a} h={h} /></div>
  );
  const price = (size: number) => (t > e.priceAt - 0.05 ? <BigGreen t={t} at={e.priceAt} text="₹99" size={size} /> : <div style={{height: size}} />);
  if (mode === 'side') {
    return (
      <AbsoluteFill>
        {phoneIn({left: 430, top: 110})}
        <div style={{position: 'absolute', left: 1000, top: 330, display: 'flex', flexDirection: 'column', gap: 4}}>
          <SmallText t={t} at={e.at} text={e.small} size={52} />
          {price(250)}
        </div>
      </AbsoluteFill>
    );
  }
  if (mode === 'split') {
    // ₹99 on the left, the phone in the middle, "call" on the right
    const pp = appear(t, e.priceAt, 0.5);
    return (
      <AbsoluteFill>
        {phoneIn({left: (1920 - 421) / 2, top: 110})}
        <div style={{position: 'absolute', right: 1920 - 700, top: 330, display: 'flex', justifyContent: 'flex-end'}}>{price(230)}</div>
        <div style={{position: 'absolute', left: 1220, top: 350, fontFamily: MONT, fontWeight: 900, fontSize: 200, letterSpacing: -7, color: W, ...riseIn(pp, 40)}}>call</div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 40, display: 'flex', justifyContent: 'center'}}><SmallText t={t} at={e.at} text={e.small} size={46} color="rgba(255,255,255,0.8)" /></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'tag') {
    // phone in the middle, a green price sticker on its corner
    const sp = pop(t, e.priceAt, 0.4);
    const x = (1920 - 421) / 2;
    return (
      <AbsoluteFill>
        {phoneIn({left: x, top: 110})}
        <div style={{position: 'absolute', left: x + 300, top: 180, scale: `${Math.max(0.01, sp)}`, opacity: Math.min(1, sp * 2), rotate: '0deg'}}>
          <div style={{padding: '22px 40px 28px', borderRadius: 34, background: `linear-gradient(180deg, ${G1}, ${G2})`, boxShadow: '0 30px 60px -20px rgba(0,0,0,0.8), 0 0 50px rgba(59,224,106,0.45)', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
            <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 130, letterSpacing: -5, lineHeight: 1, color: '#041008'}}>₹99</span>
            <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 36, color: '#041008', marginTop: 4}}>call</span>
          </div>
        </div>
        <div style={{position: 'absolute', right: 1920 - x + 50, top: 470}}><SmallText t={t} at={e.at} text="One-on-one" size={64} /></div>
        <div style={{position: 'absolute', right: 1920 - x + 50, top: 550}}><SmallText t={t} at={e.at + 0.15} text="call with me" size={64} /></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'center') {
    // no phone: the line, then a big glowing ₹99, centred
    const rp = tween(t, e.priceAt - 0.1, 0.9, EASE_OUT);
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 960 - 330, top: PRICE_TOP + 40, width: 660, height: 460, borderRadius: 999,
          background: 'radial-gradient(ellipse, rgba(59,224,106,0.30), rgba(59,224,106,0) 68%)', opacity: rp, scale: `${lerp(rp, 0.6, 1)}`}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: PRICE_TOP, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 0}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 16, ...riseIn(appear(t, e.a + 0.25, 0.45), 18)}}>
            <div style={{width: 14, height: 14, borderRadius: 99, background: G1, boxShadow: `0 0 14px ${G1}`}} />
            <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 52, color: W, letterSpacing: -0.5}}>{e.small}</span>
          </div>
          <div style={{marginTop: 10}}>{price(330)}</div>
        </div>
      </AbsoluteFill>
    );
  }
  // button: text on the left with a "Book your call" button, the phone on the right
  const bp = appear(t, e.priceAt + 0.3, 0.5);
  const pulse = 1 + Math.max(0, Math.sin((t - e.priceAt) * 5)) * 0.03;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 230, top: 250, display: 'flex', flexDirection: 'column', gap: 6}}>
        <SmallText t={t} at={e.at} text={e.small} size={56} />
        {price(250)}
        <div style={{marginTop: 26, ...riseIn(bp, 20)}}>
          <div style={{display: 'inline-flex', alignItems: 'center', gap: 16, padding: '22px 44px 26px', borderRadius: 999, background: W, scale: `${pulse}`, boxShadow: '0 0 0 6px rgba(59,224,106,0.35), 0 30px 60px -24px rgba(0,0,0,0.8)'}}>
            <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 44, color: INK_TEXT}}>Book your call</span>
            <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 44, color: G2}}>→</span>
          </div>
        </div>
      </div>
      {phoneIn({left: 1920 - 260 - 421, top: 110})}
    </AbsoluteFill>
  );
};


// ------------------------------------------------------------------------------------------------
// 2:00–3:30 option designs: "In 2022 I started documenting my journey" (props.o.yr) and
// "My certifications" (props.o.ct)
// ------------------------------------------------------------------------------------------------
const JPICS = ['j/j7', 'j/j1', 'j/j20', 'j/j9', 'j/j4', 'j/j13', 'j/j6', 'j/j21', 'j/j8', 'j/j3', 'j/j17', 'j/j11', 'j/j15', 'j/j2', 'j/j19', 'j/j10', 'j/j5', 'j/j22', 'j/j14', 'j/j12'];
const wordAt = (e: Ev, word: string, fb: number) => {
  for (const c of CAPS) for (const w of c.w) if (w.at >= e.a - 0.2 && w.at <= e.b && w.t.toLowerCase().startsWith(word.toLowerCase())) return w.at;
  return fb;
};
const Pic: React.FC<{img: string; w: number; h: number; r?: number; pos?: string; style?: React.CSSProperties}> = ({img, w, h, r = 14, pos = '50% 35%', style}) => (
  <Media style={{width: w, height: h, borderRadius: r, overflow: 'hidden', flex: 'none', boxShadow: '0 24px 50px -24px rgba(0,0,0,0.85)', ...style}}>
    <Img src={staticFile(`landing/img/${img}.jpg`)} style={{width: w, height: h, objectFit: 'cover', objectPosition: pos, display: 'block'}} />
  </Media>
);
const YearHead: React.FC<{t: number; e: Ev; size?: number; sub?: boolean}> = ({t, e, size = 230, sub = true}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2}}>
    <SmallText t={t} at={e.smallAt} text="In" size={54} />
    {t > e.bigAt - 0.05 ? <BigGreen t={t} at={e.bigAt} text="2022" size={size} /> : <div style={{height: size * 0.9}} />}
    {sub ? <SmallText t={t} at={e.subAt} text="I started documenting my journey" size={50} /> : null}
  </div>
);

const Journey: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const insta = wordAt(e, 'Instagram', e.subAt + 1.6), acc = wordAt(e, 'accountable', e.b - 0.6);
  if (mode === 'grid') {
    // an Instagram profile filling up, post by post
    const n = 9, tw = 196, th = 250, g = 6;
    const nOn = (i: number) => e.subAt - 0.2 + i * 0.32;
    const posts = JPICS.slice(0, n).filter((_, i) => t >= nOn(i)).length;
    const p = tween(t, e.a + 0.1, 0.6, EASE_OUT);
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 170, top: 0, bottom: 0, width: 760, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><YearHead t={t} e={e} /></div>
        <div style={{position: 'absolute', left: 1010, top: 70, width: 3 * tw + 2 * g + 60, padding: 30, borderRadius: 40, background: 'rgba(255,255,255,0.05)', border: '2px solid rgba(255,255,255,0.1)',
          opacity: p, translate: `${(1 - p) * 120}px 0`}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 26, marginBottom: 24}}>
            <div style={{width: 118, height: 118, borderRadius: 99, padding: 5, background: `conic-gradient(${G1}, #B8FFCB, ${G2}, ${G1})`}}>
              <div style={{borderRadius: 99, overflow: 'hidden', border: '4px solid #030806'}}><Pic img="selfie" w={100} h={100} r={99} pos="50% 30%" /></div>
            </div>
            <div style={{display: 'flex', gap: 34}}>
              {[[String(posts), 'posts'], ['2022', 'since'], ['Daily', 'updates']].map(([a, b], i) => (
                <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
                  <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 40, color: i === 0 ? G1 : W}}>{a}</span>
                  <span style={{fontFamily: TIGHT, fontWeight: 500, fontSize: 24, color: 'rgba(255,255,255,0.6)'}}>{b}</span>
                </div>
              ))}
            </div>
          </div>
          <div style={{display: 'grid', gridTemplateColumns: `repeat(3, ${tw}px)`, gap: g}}>
            {JPICS.slice(0, n).map((img, i) => {
              const q = pop(t, nOn(i), 0.3);
              return <div key={i} style={{width: tw, height: th, borderRadius: 8, background: 'rgba(255,255,255,0.06)'}}>{q > 0 ? <div style={{scale: `${q}`, opacity: Math.min(1, q * 2)}}><Pic img={img} w={tw} h={th} r={8} /></div> : null}</div>;
            })}
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  if (mode === 'streak') {
    // a year of showing up: a 2022 streak grid filling green, day after day
    const cols = 52, rows = 7, cell = 22, gap = 6, W0 = cols * (cell + gap) - gap;
    const fill = tween(t, e.subAt - 0.3, acc - e.subAt + 0.6, (x: number) => x) * cols * rows;
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center'}}><YearHead t={t} e={e} size={200} /></div>
        <div style={{position: 'absolute', left: (1920 - W0) / 2, top: 640}}>
          <div style={{display: 'grid', gridTemplateColumns: `repeat(${cols}, ${cell}px)`, gridAutoFlow: 'column', gridTemplateRows: `repeat(${rows}, ${cell}px)`, gap}}>
            {Array.from({length: cols * rows}).map((_, i) => {
              const on = i < fill, lvl = ((i * 37) % 5) / 4;
              return <div key={i} style={{width: cell, height: cell, borderRadius: 5, background: on ? `rgba(59,224,106,${0.35 + lvl * 0.65})` : 'rgba(255,255,255,0.07)', boxShadow: on && i > fill - 8 ? `0 0 14px ${G1}` : 'none'}} />;
            })}
          </div>
          <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 16}}>
            {months.map((m) => <span key={m} style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 24, color: 'rgba(255,255,255,0.45)'}}>{m}</span>)}
          </div>
        </div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 920, display: 'flex', justifyContent: 'center'}}><Pill t={t} at={acc} icon="check" text="Showing up, every day" size={40} green /></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'mosaic') {
    // the year itself is built from her photos
    const p = tween(t, e.bigAt - 0.05, 0.6, EASE_OUT);
    const imgs = [JPICS[1], JPICS[4], JPICS[0], JPICS[13]];
    const drift = (t - e.a) * 14;
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, right: 0, top: 150, display: 'flex', justifyContent: 'center'}}><SmallText t={t} at={e.smallAt} text="In" size={60} /></div>
        <Media style={{position: 'absolute', left: 0, right: 0, top: 210, display: 'flex', justifyContent: 'center', opacity: p, scale: `${lerp(p, 1.2, 1)}`, filter: `drop-shadow(0 0 30px rgba(59,224,106,0.35))`}}>
          <div style={{fontFamily: MONT, fontWeight: 900, fontSize: 520, letterSpacing: -24, lineHeight: 1, color: 'transparent', WebkitBackgroundClip: 'text', backgroundClip: 'text',
            backgroundImage: imgs.map((im) => `url(${staticFile(`landing/img/${im}.jpg`)})`).join(','),
            backgroundSize: imgs.map(() => '25.5% auto').join(','), backgroundRepeat: 'no-repeat',
            backgroundPosition: imgs.map((_, i) => `${(i / 3) * 100}% ${40 + drift * (i % 2 ? 1 : -1) * 0.25}%`).join(','),
            WebkitTextStroke: '3px rgba(59,224,106,0.9)'}}>2022</div>
        </Media>
        <div style={{position: 'absolute', left: 0, right: 0, top: 790, display: 'flex', justifyContent: 'center'}}><SmallText t={t} at={e.subAt} text="I started documenting my journey" size={58} /></div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 880, display: 'flex', justifyContent: 'center'}}><SmallText t={t} at={insta} text="on Instagram" size={46} color={G1} /></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'stories') {
    const labels = ['Day 1', 'Day 30', 'Day 100', 'Day 365', 'Day 1000'];
    const at = (i: number) => e.subAt + i * 0.45;
    const cur = labels.filter((_, i) => t >= at(i)).length - 1;
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, right: 0, top: 90, display: 'flex', justifyContent: 'center'}}><YearHead t={t} e={e} size={190} /></div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 560, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 50}}>
          {labels.map((l, i) => {
            const q = pop(t, at(i), 0.35), big = i === cur;
            const d = big ? 250 : 190;
            return (
              <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, opacity: Math.min(1, q * 2), scale: `${Math.max(0.01, q)}`}}>
                <div style={{width: d, height: d, borderRadius: 999, padding: 7, background: i <= cur ? `conic-gradient(from 200deg, ${G1}, #B8FFCB, ${G2}, ${G1})` : 'rgba(255,255,255,0.2)', boxShadow: big ? `0 0 50px rgba(59,224,106,0.45)` : 'none'}}>
                  <div style={{borderRadius: 999, overflow: 'hidden', border: '6px solid #030806'}}><Pic img={JPICS[i * 2]} w={d - 26} h={d - 26} r={999} /></div>
                </div>
                <span style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 36, color: big ? G1 : W}}>{l}</span>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    );
  }
  if (mode === 'tunnel') {
    // photos stream out of depth towards the viewer, around the year
    const N = 22;
    return (
      <AbsoluteFill style={{perspective: 900, perspectiveOrigin: '50% 45%'}}>
        {Array.from({length: N}).map((_, i) => {
          const ang = (i / N) * Math.PI * 2 + i * 0.9;
          const z = ((t - e.a) * 520 + i * 170) % (N * 170) - (N * 170 - 500);
          // photos are drawn on the media layer, above the words, so fade each one out before it reaches the words
          const k = 900 / Math.max(60, 900 - z);
          const px = 960 + Math.cos(ang) * 760 * k, py = 486 + (470 + Math.sin(ang) * 420 - 486) * k;
          const gap = Math.max(Math.abs(px - 960) - (540 + 130 * k), Math.abs(py - 520) - (210 + 170 * k));
          const op = clamp01((z + 1100) / 500) * clamp01((560 - z) / 300) * tween(t, e.a, 0.4) * clamp01(gap / 70);
          return (
            <div key={i} style={{position: 'absolute', left: 960 - 130 + Math.cos(ang) * 760, top: 470 - 170 + Math.sin(ang) * 420, transform: `translateZ(${z}px)`, opacity: op}}>
              <Pic img={JPICS[i % JPICS.length]} w={260} h={340} r={18} />
            </div>
          );
        })}
        <div style={{position: 'absolute', zIndex: 5, left: 960 - 620, top: 540 - 330, width: 1240, height: 560, borderRadius: 999, background: 'radial-gradient(closest-side, rgba(3,8,6,0.97) 55%, rgba(3,8,6,0.8) 75%, rgba(3,8,6,0) 100%)'}} />
        <div style={{position: 'absolute', zIndex: 6, left: 0, right: 0, top: 0, bottom: 40, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><YearHead t={t} e={e} size={250} /></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'timeline') {
    const years = ['2022', '2023', '2024', '2025', 'Today'];
    const gx = 380, x0 = 200;
    const pan = 0;
    const ya = (i: number) => e.subAt - 0.3 + i * 0.6;
    const lineW = tween(t, e.bigAt, (ya(4) - e.bigAt) + 0.4, (x: number) => x) * gx * 4;
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, right: 0, top: 70, display: 'flex', justifyContent: 'center'}}><SmallText t={t} at={e.subAt} text="I started documenting my journey" size={52} /></div>
        <div style={{position: 'absolute', left: x0 + pan, top: 600}}>
          <div style={{position: 'absolute', left: 0, top: -3, width: lineW, height: 6, borderRadius: 3, background: G1, boxShadow: `0 0 18px ${G1}`}} />
          {years.map((y, i) => {
            const q = pop(t, i === 0 ? e.bigAt : ya(i), 0.35);
            const up = i % 2 === 0;
            return (
              <div key={i} style={{position: 'absolute', left: i * gx, top: 0}}>
                <div style={{position: 'absolute', left: -16, top: -16, width: 32, height: 32, borderRadius: 99, background: q > 0 ? G1 : 'rgba(255,255,255,0.2)', boxShadow: q > 0 ? `0 0 24px ${G1}` : 'none', scale: `${Math.max(0.3, q)}`}} />
                <div style={{position: 'absolute', left: -150, top: up ? 50 : -150, width: 300, textAlign: 'center', opacity: Math.min(1, q * 2)}}>
                  <span style={{fontFamily: MONT, fontWeight: 900, fontSize: i === 0 ? 120 : 64, letterSpacing: -2, ...(i === 0 ? GREEN_TEXT : {color: W})}}>{y}</span>
                </div>
                <div style={{position: 'absolute', left: -110, top: up ? -400 : 60, scale: `${Math.max(0.01, q)}`, opacity: Math.min(1, q * 2)}}>
                  <Pic img={JPICS[i * 3 + 1]} w={220} h={300} r={16} style={{border: '5px solid #fff'}} />
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    );
  }
  if (mode === 'film') {
    // camera-roll strips running past, with a recording UI
    const strip = (x: number, dir: number, off: number) => (
      <div style={{position: 'absolute', left: x, top: 0, width: 300, height: 1080, overflow: 'hidden', background: '#0b0f0c', borderLeft: '2px solid rgba(255,255,255,0.08)', borderRight: '2px solid rgba(255,255,255,0.08)'}}>
        <div style={{position: 'absolute', left: 0, top: (((t - e.a) * 160 * dir + off) % 1600) - 1600, display: 'flex', flexDirection: 'column', gap: 24, padding: '0 24px'}}>
          {[...JPICS, ...JPICS].slice(off / 100, off / 100 + 12).map((img, i) => <Pic key={i} img={img} w={252} h={330} r={10} />)}
        </div>
      </div>
    );
    const rec = Math.floor((t - e.a) * 2) % 2 === 0;
    const s = Math.max(0, t - e.a);
    return (
      <AbsoluteFill>
        {strip(90, 1, 0)}
        {strip(1530, -1, 600)}
        <div style={{position: 'absolute', left: 470, right: 470, top: 0, bottom: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><YearHead t={t} e={e} size={230} /></div>
        <div style={{position: 'absolute', left: 470, top: 60, display: 'flex', alignItems: 'center', gap: 14}}>
          <div style={{width: 22, height: 22, borderRadius: 99, background: '#FF3B30', opacity: rec ? 1 : 0.25}} />
          <span style={{fontFamily: TIGHT, fontWeight: 700, fontSize: 30, color: W, letterSpacing: 2}}>REC  00:{String(Math.floor(s)).padStart(2, '0')}:{String(Math.floor((s % 1) * 30)).padStart(2, '0')}</span>
        </div>
        {[[470, 40], [1450 - 40, 40], [470, 1000], [1450 - 40, 1000]].map(([x, y], i) => (
          <div key={i} style={{position: 'absolute', left: x, top: y, width: 40, height: 40, borderColor: 'rgba(255,255,255,0.6)', borderStyle: 'solid', borderWidth: `${i < 2 ? 4 : 0}px ${i % 2 ? 4 : 0}px ${i >= 2 ? 4 : 0}px ${i % 2 ? 0 : 4}px`}} />
        ))}
      </AbsoluteFill>
    );
  }
  // polaroids: straight prints dropping into a row, each with a handwritten date
  const notes = ['Jan 2022', 'Day 30', 'Day 100', 'Day 365'];
  const at = (i: number) => e.subAt - 0.1 + i * 0.5;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, top: 70, display: 'flex', justifyContent: 'center'}}><YearHead t={t} e={e} size={170} /></div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 500, display: 'flex', justifyContent: 'center', gap: 44}}>
        {notes.map((n, i) => {
          const q = tween(t, at(i), 0.45, EASE_OUT);
          return (
            <Media key={i} style={{background: '#FAFAF7', padding: '16px 16px 0', borderRadius: 6, boxShadow: '0 40px 60px -30px rgba(0,0,0,0.9)', opacity: Math.min(1, q * 2), translate: `0 ${(1 - q) * -260}px`, scale: `${lerp(q, 1.25, 1)}`}}>
              <Img src={staticFile(`landing/img/${JPICS[i * 4 + 2]}.jpg`)} style={{width: 280, height: 300, objectFit: 'cover', objectPosition: '50% 35%', display: 'block'}} />
              <div style={{height: 76, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: HAND, fontWeight: 700, fontSize: 46, color: '#1a1a1a'}}>{n}</div>
            </Media>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const CERT_NAME: Record<string, string> = {cert1: 'Diploma in Fitness', cert3: 'ISSA Personal Coach', cert5: 'INFS Clinical Nutrition', cert2: 'Advanced Fitness', cert4: 'Nutrition'};
const CertImg: React.FC<{img: string; w: number; r?: number; style?: React.CSSProperties}> = ({img, w, r = 10, style}) => (
  <Media style={{width: w, height: w * 0.705, borderRadius: r, overflow: 'hidden', background: W, boxShadow: '0 30px 60px -26px rgba(0,0,0,0.85)', flex: 'none', ...style}}>
    <Img src={staticFile(`landing/img/${img}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block'}} />
  </Media>
);
const CertsX: React.FC<{t: number; e: Ev; mode: string}> = ({t, e, mode}) => {
  const it = e.items as {at: number; img: string}[];
  const n = it.length;
  const cur = Math.max(0, it.filter((x) => t >= x.at - 0.05).length - 1);
  const fc = (() => { // fractional current index, eased between items
    let f = 0;
    for (let i = 1; i < n; i++) f += tween(t, it[i].at - 0.15, 0.5, EASE_IN_OUT);
    return f;
  })();
  const title = <div style={{position: 'absolute', left: 0, right: 0, top: 70, display: 'flex', justifyContent: 'center'}}><SmallText t={t} at={e.a + 0.05} text={e.title} size={48} color="rgba(255,255,255,0.75)" /></div>;
  const count = (top: number) => (
    <div style={{position: 'absolute', left: 0, right: 0, top, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 14}}>
      <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 64, ...GREEN_TEXT}}>{cur + 1}</span>
      <span style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 34, color: 'rgba(255,255,255,0.55)'}}>of {n}</span>
    </div>
  );
  if (mode === 'carousel' || mode === 'coverflow') {
    const flow = mode === 'coverflow';
    return (
      <AbsoluteFill>
        {title}
        <div style={{position: 'absolute', left: 0, right: 0, top: flow ? 200 : 170, height: 640, perspective: flow ? 1600 : 2200, perspectiveOrigin: '50% 50%'}}>
          {it.map((c, i) => {
            const d = i - fc, q = pop(t, Math.min(c.at, e.a + 0.15 + i * 0.08), 0.4);
            const st: React.CSSProperties = flow
              ? {transform: `translateX(${d === 0 ? 0 : Math.sign(d) * (300 + Math.min(Math.abs(d), 3) * 170 - 170)}px) translateZ(${-Math.min(Math.abs(d), 1) * 260}px) rotateY(${-Math.max(-1, Math.min(1, d)) * 55}deg)`, zIndex: 10 - Math.round(Math.abs(d) * 2)}
              : {transform: `rotateY(${-d * 72}deg) translateZ(420px) scale(0.82)`, zIndex: 10 - Math.round(Math.abs(d) * 2), filter: `brightness(${1 - Math.min(Math.abs(d), 2) * 0.3})`};
            return (
              <div key={i} style={{position: 'absolute', left: 960 - 340, top: 40, transformStyle: 'preserve-3d', opacity: Math.min(1, q * 2) * (flow ? 1 : clamp01(1.6 - Math.abs(d) * 0.5)), ...st}}>
                <CertImg img={c.img} w={680} />
                {flow ? <div style={{marginTop: 8, transform: 'scaleY(-1)', opacity: 0.18, maskImage: 'linear-gradient(0deg, #000, transparent 45%)'}}><CertImg img={c.img} w={680} style={{boxShadow: 'none'}} /></div> : null}
              </div>
            );
          })}
        </div>
        {!flow ? <div style={{position: 'absolute', left: 0, right: 0, top: 830, display: 'flex', justifyContent: 'center'}}><span key={cur} style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 48, color: W, opacity: tween(t, it[cur].at, 0.3)}}>{CERT_NAME[it[cur].img]}</span></div> : null}
      </AbsoluteFill>
    );
  }
  if (mode === 'spotlight') {
    const w = 330, g = 24, x0 = (1920 - (n * w + (n - 1) * g)) / 2;
    return (
      <AbsoluteFill>
        {title}
        {it.map((c, i) => {
          const on = i === cur, seen = t >= c.at - 0.05;
          const q = tween(t, c.at - 0.05, 0.35, EASE_OUT);
          return (
            <div key={i} style={{position: 'absolute', left: x0 + i * (w + g), top: 0}}>
              <div style={{position: 'absolute', left: -60, top: 0, width: w + 120, height: 900, opacity: on ? q * 0.9 : 0,
                background: 'linear-gradient(180deg, rgba(220,255,230,0.0) 0%, rgba(160,255,190,0.16) 45%, rgba(59,224,106,0.10) 100%)', clipPath: `polygon(${(w + 120) / 2 - 30}px 0, ${(w + 120) / 2 + 30}px 0, 100% 100%, 0 100%)`}} />
              <div style={{position: 'absolute', left: 0, top: 420, filter: `brightness(${on ? 1 : seen ? 0.55 : 0.18}) saturate(${on ? 1 : 0.6})`, scale: `${on ? lerp(q, 1, 1.1) : 1}`, transformOrigin: '50% 100%'}}>
                <div style={{padding: 10, background: '#141414', borderRadius: 6, boxShadow: on ? '0 0 60px rgba(59,224,106,0.35)' : 'none'}}><CertImg img={c.img} w={w - 20} r={2} /></div>
              </div>
            </div>
          );
        })}
        <div style={{position: 'absolute', left: 0, right: 0, top: 780, display: 'flex', justifyContent: 'center'}}><span key={cur} style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 50, color: W, opacity: tween(t, it[cur].at, 0.3)}}>{CERT_NAME[it[cur].img]}</span></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'stamp') {
    // each certificate lands centre stage and gets a "Verified" seal, then joins the pile on the left
    return (
      <AbsoluteFill>
        {title}
        {it.map((c, i) => {
          if (t < c.at - 0.05) return null;
          const q = tween(t, c.at - 0.05, 0.4, EASE_OUT);
          const gone = i < cur ? tween(t, it[i + 1].at - 0.1, 0.45, EASE_IN_OUT) : 0;
          const x = lerp(gone, 960 - 400, 150 + i * 26), y = lerp(gone, 200, 300 + i * 26), w = lerp(gone, 800, 300);
          const s = tween(t, c.at + 0.25, 0.22, EASE_OUT);
          return (
            <div key={i} style={{position: 'absolute', left: x, top: y, opacity: Math.min(1, q * 2), scale: `${lerp(q, 1.25, 1)}`, zIndex: i}}>
              <CertImg img={c.img} w={w} />
              {gone < 0.5 ? (
                <div style={{position: 'absolute', right: -40, bottom: -40, width: 190, height: 190, borderRadius: 999, border: `8px solid ${G1}`, background: 'rgba(3,8,6,0.85)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
                  opacity: s, scale: `${lerp(s, 1.8, 1)}`, boxShadow: `0 0 40px rgba(59,224,106,0.5)`}}>
                  <Check t={t} at={c.at + 0.3} size={70} />
                  <span style={{fontFamily: TIGHT, fontWeight: 800, fontSize: 28, color: G1, letterSpacing: 2, marginTop: 6}}>VERIFIED</span>
                </div>
              ) : null}
            </div>
          );
        })}
        {count(870)}
      </AbsoluteFill>
    );
  }
  if (mode === 'orbit') {
    return (
      <AbsoluteFill>
        {title}
        <div style={{position: 'absolute', left: 960 - 150, top: 520 - 150, zIndex: 5}}>
          <div style={{width: 300, height: 300, borderRadius: 999, padding: 8, background: `conic-gradient(${G1}, #B8FFCB, ${G2}, ${G1})`, boxShadow: '0 0 70px rgba(59,224,106,0.4)'}}>
            <div style={{borderRadius: 999, overflow: 'hidden', border: '6px solid #030806'}}><Pic img="selfie" w={272} h={272} r={999} pos="50% 30%" /></div>
          </div>
        </div>
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}><ellipse cx={960} cy={520} rx={700} ry={210} fill="none" stroke="rgba(59,224,106,0.3)" strokeWidth={3} strokeDasharray="10 14" /></svg>
        {it.map((c, i) => {
          const q = pop(t, c.at, 0.4);
          const ang = (i / n) * Math.PI * 2 + (t - e.a) * 0.5 + Math.PI / 2;
          const depth = (Math.sin(ang) + 1) / 2; // 1 = front
          const w = lerp(depth, 260, 420);
          return (
            <div key={i} style={{position: 'absolute', left: 960 + Math.cos(ang) * 700 - w / 2, top: 520 + Math.sin(ang) * 210 - w * 0.35, zIndex: depth > 0.5 ? 10 : 1, opacity: Math.min(1, q * 2) * lerp(depth, 0.55, 1), scale: `${Math.max(0.01, q)}`, filter: `brightness(${lerp(depth, 0.6, 1)})`}}>
              <CertImg img={c.img} w={w} />
            </div>
          );
        })}
        {count(960)}
      </AbsoluteFill>
    );
  }
  if (mode === 'flip') {
    const w = 330, g = 26, x0 = (1920 - (n * w + (n - 1) * g)) / 2;
    return (
      <AbsoluteFill>
        {title}
        {it.map((c, i) => {
          const f = tween(t, c.at - 0.1, 0.55, EASE_IN_OUT);
          const ang = f * 180;
          const on = i === cur;
          return (
            <div key={i} style={{position: 'absolute', left: x0 + i * (w + g), top: 360, width: w, height: w * 0.705 + 0, perspective: 1200}}>
              <div style={{position: 'relative', width: '100%', height: '100%', transformStyle: 'preserve-3d', transform: `rotateY(${ang}deg) scale(${on ? 1.12 : 1})`}}>
                <div style={{position: 'absolute', inset: 0, backfaceVisibility: 'hidden', borderRadius: 14, background: 'linear-gradient(160deg, #0f2a19, #06120a)', border: '2px solid rgba(59,224,106,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                  <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 64, ...GREEN_TEXT}}>{`0${i + 1}`}</span>
                </div>
                <div style={{position: 'absolute', inset: 0, backfaceVisibility: 'hidden', transform: 'rotateY(180deg)'}}><CertImg img={c.img} w={w} r={14} style={{boxShadow: on ? '0 0 50px rgba(59,224,106,0.45)' : undefined}} /></div>
              </div>
            </div>
          );
        })}
        <div style={{position: 'absolute', left: 0, right: 0, top: 680, display: 'flex', justifyContent: 'center'}}><span key={cur} style={{fontFamily: TIGHT, fontWeight: 750, fontSize: 48, color: W, opacity: tween(t, it[cur].at + 0.2, 0.3)}}>{CERT_NAME[it[cur].img]}</span></div>
      </AbsoluteFill>
    );
  }
  if (mode === 'zoom') {
    // fly through the certificates: each rushes past and the next is revealed behind it
    return (
      <AbsoluteFill style={{perspective: 1000}}>
        {title}
        {it.map((c, i) => {
          const z = lerp(tween(t, c.at - 0.6, 0.6, EASE_OUT), -1400, 0) + (i < n - 1 ? tween(t, it[i + 1].at - 0.15, 0.45, EASE_IN) * 1100 : 0);
          const op = clamp01((z + 1500) / 800) * clamp01((900 - z) / 300);
          return (
            <div key={i} style={{position: 'absolute', left: 960 - 420, top: 170, transform: `translateZ(${z}px)`, opacity: op, zIndex: 20 - i, filter: z > 300 ? `blur(${(z - 300) / 40}px)` : undefined}}>
              <CertImg img={c.img} w={840} />
            </div>
          );
        })}
        {count(850)}
      </AbsoluteFill>
    );
  }
  // type: the names she says go huge, with the certificate rising behind the letters
  const named = [{w: 'NASM', at: wordAt(e, 'NASM', it[1].at), img: 'cert1'}, {w: 'ISSA', at: wordAt(e, 'ISSA', it[2].at), img: 'cert3'}, {w: 'INFS', at: wordAt(e, 'INFS', it[3].at), img: 'cert5'}];
  const ni = Math.max(-1, named.filter((x) => t >= x.at - 0.05).length - 1);
  const more = wordAt(e, 'and', e.b - 0.6);
  return (
    <AbsoluteFill>
      {title}
      {ni >= 0 ? (() => {
        const x = named[ni];
        const q = tween(t, x.at - 0.05, 0.45, EASE_OUT);
        return (
          <React.Fragment key={ni}>
            <div style={{position: 'absolute', left: 960 - 360, top: 280, opacity: q, translate: `0 ${(1 - q) * 120}px`, scale: `${lerp(q, 0.9, 1)}`}}><CertImg img={x.img} w={720} /></div>
            <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center', opacity: q}}>
              <span style={{fontFamily: MONT, fontWeight: 900, fontSize: 330, letterSpacing: -12, lineHeight: 1, ...GREEN_TEXT, filter: `${GLOW}${q < 1 ? ` blur(${(1 - q) * 14}px)` : ''}`, scale: `${lerp(q, 1.2, 1)}`}}>{x.w}</span>
            </div>
          </React.Fragment>
        );
      })() : null}
      <div style={{position: 'absolute', left: 0, right: 0, top: 860, display: 'flex', justifyContent: 'center'}}><Pill t={t} at={more} text="+ 2 more certifications" size={40} /></div>
    </AbsoluteFill>
  );
};

// WhatsApp logo that pops in beside her when she says "WhatsApp"
const WA_PATH = 'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z';
const WhatsAppSide: React.FC<{t: number; e: Ev}> = ({t, e}) => {
  const p = pop(t, e.a, 0.45);
  const out = 1 - tween(t, e.b - 0.3, 0.3, EASE_IN);
  const bob = Math.sin((t - e.a) * 2.2) * 6;
  const S = 230;
  return (
    <div style={{position: 'absolute', left: 1440, top: 250 + bob, width: S, height: S, opacity: Math.min(1, p * 1.6) * out, scale: `${Math.max(0.01, p)}`}}>
      <div style={{position: 'absolute', inset: -70, borderRadius: 999, background: 'radial-gradient(circle, rgba(37,211,102,0.45), rgba(37,211,102,0) 68%)'}} />
      <div style={{position: 'absolute', inset: 0, borderRadius: 58, background: 'linear-gradient(160deg, #3BE07A, #1DAA55)', boxShadow: '0 30px 60px -20px rgba(0,0,0,0.6), inset 0 2px 0 rgba(255,255,255,0.35)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <svg viewBox="0 0 24 24" width={S * 0.62} height={S * 0.62}><path d={WA_PATH} fill="#fff" /></svg>
      </div>
    </div>
  );
};

const COMPONENTS: Record<string, React.FC<{t: number; e: Ev}>> = {
  nametag: NameTag, chips: Chips, stats: Stats, bullets: Bullets, photo: PhotoSide, ba: BA, client2: Client2,
  testimonial: TestimonialCut, price: Price, hero: Hero, steps: Steps, certs: Certs, feature: Feature, foods: Foods,
  chats: Chats, offer: Offer, cta: CTA, endcard: EndCard, clip: Clip, wa: WhatsAppSide,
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

export const Landing: React.FC<{layer?: Layer; cap?: string; bg?: string; o?: Record<string, string>}> = ({layer = 'all', cap = 'tier', bg = 'grid', o = {}}) => {
  const t = useCurrentFrame() / FPS;
  o = {chips: 'stack', net: 'combo', bul: 'cards', photo: 'split', c2: 'steps', nm: 'center', pc: 'pill', tst: 'glow', pr: 'center', bd: 'blur', yr: 'tunnel', ct: 'coverflow', sp: 'A', ec: 'A', ...o};
  const FULL = (o.photo ? [...FULLSCREEN, 'photo'] : FULLSCREEN).filter((k) => !(k === 'clip' && o.bd === 'pip'));
  const active = EVENTS.filter((e) => t >= e.a && t <= e.b + 0.3);
  const full = active.find((e) => FULL.includes(e.kind) && t >= e.a && t < e.b);
  const hide = active.some((e) => e.hide && t >= e.a && t < e.b);
  return (
    <LayerCtx.Provider value={layer}>
     <OptCtx.Provider value={{cap, bg, o}}>
      <AbsoluteFill style={{backgroundColor: layer === 'all' ? '#000' : 'transparent', visibility: layer === 'media' ? 'hidden' : 'visible'}}>
        {layer === 'all' ? <Footage t={t} /> : null}
        {layer === 'back' ? (!hide && !full ? <Captions t={t} dark={false} /> : null) : <>
        {active
          .filter((e) => !FULL.includes(e.kind) && !full)
          .map((e, i) => {
            const C = COMPONENTS[e.kind];
            return <C key={i} t={t} e={e} />;
          })}
        {full ? React.createElement(COMPONENTS[full.kind], {t, e: full}) : null}
        {!hide ? <Captions t={t} dark={!!full} left={full?.kind === 'photo' && o.photo === 'split'} photo={full?.kind === 'photo' || (full?.kind === 'testimonial' && o.tst === 'full')} plain={full?.kind === 'testimonial' && o.tst === 'glow' ? TST_CAP : full?.kind === 'price' && o.pr === 'center' ? PRICE_CAP : undefined} /> : null}
        </>}
      </AbsoluteFill>
     </OptCtx.Provider>
    </LayerCtx.Provider>
  );
};
