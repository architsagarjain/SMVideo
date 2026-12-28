// Shared pieces: type, easing, camera, water, particles. Plates keep their own 1122x1402 geometry; Cam scales them to the frame.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, Easing, getInputProps, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
export const PW = 1122, PH = 1402, FIT = 1080 / PW, M = 72;
export const INK = '#2E3192', ORANGE = '#F26522', WHITE = '#fff';
// headline cut, text cut, size factor, tracking, capitals. The film runs in FONT; tools/font_board.sh renders the others.
export const FONTS: Record<string, [string, string, number, number, boolean]> = {A: ['outfit-800', 'outfit-600', 1, -0.025, false], B: ['urbanist-800', 'urbanist-700', 1.04, -0.02, false], C: ['poppins-700', 'poppins-600', 0.94, -0.035, false],
  D: ['saira-extra-condensed-800', 'saira-extra-condensed-700', 1.24, 0, false], E: ['big-shoulders-display-900', 'big-shoulders-display-800', 1.16, 0, true], F: ['bebas-neue-400', 'bebas-neue-400', 1.26, 0.005, true]};
const FONT = FONTS[(getInputProps() as any).font ?? 'A'];
export const useFont = () => {
  const [ok, set] = React.useState(false), [h] = React.useState(() => delayRender('font'));
  React.useEffect(() => { Promise.all([['Head', FONT[0]], ['Text', FONT[1]], ['Since', 'crimson-600-italic']].map(([n, f]) => new FontFace(n, `url(${staticFile(`fonts/${f}.woff2`)})`).load().then((l) => (document as any).fonts.add(l)))).then(() => { set(true); continueRender(h); }); }, [h]);
  return ok;
};
let pen: CanvasRenderingContext2D | null = null; const seen: Record<string, number> = {};
const widthOf = (s: string, fam: string) => { const k = fam + s; if (seen[k]) return seen[k]; pen ??= document.createElement('canvas').getContext('2d')!; pen.font = `200px ${fam}`; return (seen[k] = pen.measureText(s).width / 200 + FONT[3] * s.length); };
export const x = (n: string) => staticFile(`x/${n}`);
export const Off = React.createContext(0);
export const useF = () => useCurrentFrame() - React.useContext(Off);           // 0 = the cut into this scene
const cl = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
export const OUT = Easing.bezier(0.16, 1, 0.3, 1), IO = Easing.bezier(0.72, 0, 0.18, 1), SOFT = Easing.bezier(0.4, 0, 0.1, 1), LAND = Easing.bezier(0.3, 0.2, 0.1, 1), LIN = (n: number) => n;
export const mv = (f: number, a: number, b: number, from: number, to: number, e: (n: number) => number = OUT) => interpolate(f, [a, b], [from, to], {...cl, easing: e});

// Type: whole words rise out of a hard edge, one after the other. Never wider than `fit`.
export const Drop: React.FC<{at: number; size: number; children: string; color?: string; light?: boolean; left?: number; top: number; fit?: number; center?: boolean; out?: number; step?: number; dur?: number; soft?: boolean}> =
  ({at, size, children, color = WHITE, light, left = M, top, fit, center, out, step = 5, dur = 24, soft}) => {
    const f = useF(), t = FONT[4] ? children.toUpperCase() : children, fam = light ? 'Text' : 'Head', max = fit ?? (center ? 1080 - 2 * M : 1080 - M - left), z = Math.min(size * FONT[2], max / widthOf(t.replace(/\d/g, '0'), fam));
    if (f < at - 1) return null;
    return (
      <div style={{position: 'absolute', left: center ? 0 : left - z * 0.05, right: center ? 0 : undefined, top: top + size * 0.49 - z * 0.62, textAlign: center ? 'center' : 'left', fontFamily: fam, fontSize: z, lineHeight: 1, letterSpacing: `${FONT[3]}em`, color, whiteSpace: 'pre', fontVariantNumeric: 'tabular-nums', filter: soft ? 'drop-shadow(0 3px 22px rgba(8,24,84,.42))' : undefined}}>
        {t.split(' ').map((w, i) => <React.Fragment key={i}>{i > 0 && ' '}<span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'top', padding: '0.12em 0.06em 0.2em', margin: '0 -0.06em'}}>
          <span style={{display: 'inline-block', transform: `translateY(${mv(f, at + i * step, at + i * step + dur, 118, 0, OUT) + (out === undefined ? 0 : mv(f, out, out + 14, 0, -118, IO))}%)`}}>{w}</span></span></React.Fragment>)}
      </div>
    );
  };
// A scene rendered in 3D (tools/g3), played frame for frame
export const Seq: React.FC<{n: string; f: number; ripple?: number}> = ({n, f, ripple}) => {
  const src = staticFile(`${n}/${String(Math.round(f) + 100).padStart(3, '0')}.jpg`), full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1350};
  return <><Img src={src} style={full} />{ripple && [0, 1].map((k) => {
    const per = k ? 43 : 29, m = `repeating-linear-gradient(180deg, transparent 0px, #000 ${per * 0.35}px, #000 ${per * 0.5}px, transparent ${per * 0.85}px, transparent ${per}px)`, pos = `0 ${(k ? -1 : 1) * f * 0.7}px`;
    return <div key={k} style={{position: 'absolute', left: 0, top: ripple, width: 1080, height: 1350 - ripple, overflow: 'hidden', opacity: 0.8, WebkitMaskImage: m, maskImage: m, WebkitMaskPosition: pos, maskPosition: pos}}><Img src={src} style={{...full, top: -ripple, transform: `translate(${(k ? -1 : 1) * 5 * Math.sin(f / 13 + k * 2)}px, ${(k ? 3 : -3) * Math.cos(f / 15)}px)`}} /></div>; })}</>;
};

// Camera over a plate: zoom s about plate point (fx, fy), never past the plate's edge unless free
export const Cam: React.FC<{s?: number; fx?: number; fy?: number; dx?: number; dy?: number; r?: number; blur?: number; free?: boolean; children: React.ReactNode}> = ({s = 1, fx = PW / 2, fy = PH / 2, dx = 0, dy = 0, r = 0, blur = 0, free, children}) => {
  const lim = (d: number, c: number, len: number) => Math.min(c * (s - 1), Math.max((len - c) * (1 - s), d));
  if (!free) { dx = lim(dx, fx, PW); dy = lim(dy, fy, PH); }
  return <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transformOrigin: '0 0', transform: `scale(${FIT}) translate(${dx + fx}px, ${dy + fy}px) rotate(${r}deg) scale(${s}) translate(${-fx}px, ${-fy}px)`, filter: blur > 0.2 ? `blur(${blur}px)` : undefined}}>{children}</div>;
};
export const L: React.FC<{n: string; o?: number; px?: number; py?: number; style?: React.CSSProperties}> = ({n, o = 1, px = 0, py = 0, style}) => o <= 0.003 ? null : <Img src={x(n)} style={{position: 'absolute', left: px, top: py, opacity: o, maxWidth: 'none', ...style}} />;

// Living water: displaced copies of the plate seen through drifting horizontal bands
export const Water: React.FC<{n: string; f: number; y: number; o?: number; amp?: number}> = ({n, f, y, o = 0.7, amp = 4}) => (
  <>{[0, 1].map((k) => {
    const per = k ? 47 : 31, m = `repeating-linear-gradient(180deg, transparent 0px, #000 ${per * 0.35}px, #000 ${per * 0.5}px, transparent ${per * 0.85}px, transparent ${per}px)`, pos = `0 ${(k ? -1 : 1) * f * 0.8}px`;
    return <div key={k} style={{position: 'absolute', left: 0, top: y, width: PW, height: PH - y, overflow: 'hidden', opacity: o, WebkitMaskImage: m, maskImage: m, WebkitMaskPosition: pos, maskPosition: pos}}>
      <Img src={x(n)} style={{position: 'absolute', left: 0, top: -y, transform: `translate(${(k ? -1 : 1) * amp * Math.sin(f / 13 + k * 2)}px, ${(k ? 2 : -2) * Math.cos(f / 15)}px)`}} /></div>;
  })}</>
);
// Crumbs and dust shed by something heavy leaving the ground
export const Debris: React.FC<{f: number; x0: number; x1: number; y: number; floor: number; n?: number; a?: number; b?: number; color?: string}> = ({f, x0, x1, y, floor, n = 70, a = 0, b = 90, color = '#5b4a3d'}) => (
  <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
    {Array.from({length: n}, (_, i) => {
      const r = (k: string) => random(`d${i}${k}`), t = f - (a + (b - a) * r('t') ** 1.3); if (t < 0) return null;
      const px = x0 + (x1 - x0) * r('x') + (r('v') - 0.5) * t * 0.8, py = y - 30 * r('y') + 0.42 * t * t, s = 1.2 + 6 * r('s') ** 3; if (py > floor) return null;
      return <ellipse key={i} cx={px} cy={py} rx={s} ry={s * (0.8 + Math.min(1.4, t * 0.03))} fill={color} opacity={0.9} />;
    })}
  </svg>
);
export const Bloom: React.FC<{cx: number; cy: number; r: number; o: number; c?: string}> = ({cx, cy, r, o, c = '255,140,40'}) => o <= 0.004 ? null : (
  <div style={{position: 'absolute', left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, opacity: o, mixBlendMode: 'screen', background: `radial-gradient(closest-side, rgba(${c},.95) 0%, rgba(${c},.55) 30%, rgba(${c},.18) 62%, transparent 100%)`}} />
);
export const Rope: React.FC<{x1: number; y1: number; x2: number; y2: number; w?: number; c?: string}> = ({x1, y1, x2, y2, w = 2.4, c = '#20242e'}) => <svg width={PW} height={PH} style={{position: 'absolute', inset: 0, overflow: 'visible'}}><line x1={x1} y1={y1} x2={x2} y2={y2} stroke={c} strokeWidth={w} /></svg>;
export const Fill = AbsoluteFill;
