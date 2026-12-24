// V2 building blocks: type system, palette, plate, grounded machine. One layout for every scene.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, useCurrentFrame, staticFile, continueRender, delayRender} from 'remotion';

export const C = {navy: '#07173B', navyDeep: '#030B20', blue: '#1F55D0', white: '#FFFFFF', soft: '#C9D8F5', yellow: '#F7CB15'};
export const HEAD = 'SofiaXC', TEXT = 'Sofia';
export const M = 84;                       // side margin
if (typeof document !== 'undefined') {
  const h = delayRender('v2 fonts');
  Promise.all(([[HEAD, 'sofia-sans-extra-condensed', 900], [HEAD, 'sofia-sans-extra-condensed', 800], [TEXT, 'sofia-sans', 500], [TEXT, 'sofia-sans', 700]] as const)
    .map(([f, n, w]) => new FontFace(f, `url(${staticFile(`fonts/${n}-latin-${w}-normal.woff2`)})`, {weight: String(w)}).load().then((l) => (document as any).fonts.add(l))))
    .then(() => continueRender(h));
}
export const src = (n: string) => staticFile(`v2/${n}`);

export const Plate: React.FC<{name: string; style?: React.CSSProperties}> = ({name, style}) => (
  <Img src={src(name)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);

// Big figure or headline in the heavy condensed cut.
export const Head: React.FC<{children: React.ReactNode; size: number; color?: string; style?: React.CSSProperties}> = ({children, size, color = C.white, style}) => (
  <div style={{fontFamily: HEAD, fontWeight: 900, fontSize: size, lineHeight: 0.78, letterSpacing: '-0.012em', color, whiteSpace: 'nowrap', ...style}}>{children}</div>
);
export const Line: React.FC<{children: React.ReactNode; size?: number; color?: string; weight?: number; style?: React.CSSProperties}> = ({children, size = 46, color = C.white, weight = 500, style}) => (
  <div style={{fontFamily: TEXT, fontWeight: weight, fontSize: size, lineHeight: 1.15, letterSpacing: '-0.01em', color, ...style}}>{children}</div>
);

// Machine standing on a floor: contact shadow under the feet plus an optional mirror reflection. x = centre, y = floor line.
export const Machine: React.FC<{name: string; ar: number; h: number; x: number; y: number; reflect?: number; shadow?: number; flip?: boolean; grade?: string; z?: number}> =
  ({name, ar, h, x, y, reflect = 0.22, shadow = 0.5, flip, grade = 'none', z}) => {
    const w = h * ar, f = flip ? 'scaleX(-1)' : '';
    return (
      <div style={{position: 'absolute', left: x - w / 2, top: y - h, width: w, height: h, zIndex: z}}>
        <div style={{position: 'absolute', left: '2%', right: '2%', bottom: -h * 0.015, height: Math.min(h * 0.16, w * 0.2), borderRadius: '50%', background: `radial-gradient(closest-side, rgba(3,10,30,${shadow * 0.8}), rgba(3,10,30,0))`}} />
        {/* occlusion that follows every foot and wheel: the machine's own base, blackened, nudged down and blurred */}
        <Img src={src(name)} style={{position: 'absolute', left: 0, top: h * 0.018, width: w, height: h, transform: f, opacity: shadow, filter: `brightness(0) blur(${Math.max(5, h * 0.012)}px)`,
          WebkitMaskImage: 'linear-gradient(0deg, #000 0%, #000 12%, transparent 26%)', maskImage: 'linear-gradient(0deg, #000 0%, #000 12%, transparent 26%)'}} />
        {reflect > 0 && (
          <Img src={src(name)} style={{position: 'absolute', left: 0, top: h * 0.985, width: w, height: h, transform: `${f} scaleY(-1)`, opacity: reflect, filter: `blur(3px) ${grade === 'none' ? '' : grade}`,
            WebkitMaskImage: 'linear-gradient(0deg, #000 0%, transparent 34%)', maskImage: 'linear-gradient(0deg, #000 0%, transparent 34%)'}} />
        )}
        <Img src={src(name)} style={{position: 'absolute', inset: 0, width: w, height: h, transform: f, filter: grade}} />
      </div>
    );
  };
export const Fill = AbsoluteFill;

// ---------- motion
// Scenes mount before their cut, so their clock runs from a negative frame: 0 is the cut itself.
export const Offset = React.createContext(0);
// V3 slows scenes down without retiming every key: Warp maps real frames after the cut to scene frames.
export const Warp = React.createContext((r: number) => r);
export const useF = () => React.useContext(Warp)(useCurrentFrame() - React.useContext(Offset));
const clampO = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
export const OUT = Easing.bezier(0.16, 1, 0.3, 1), INOUT = Easing.bezier(0.76, 0, 0.18, 1), SOFT = Easing.bezier(0.33, 0, 0.15, 1);
export const mv = (f: number, a: number, b: number, from: number, to: number, e: (n: number) => number = OUT) => interpolate(f, [a, b], [from, to], {...clampO, easing: e});

// Text rises out of a hard baseline mask. No bounce, no fade.
export const Rise: React.FC<{at: number; dur?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({at, dur = 24, children, style}) => {
  const f = useF();
  return (
    <div style={{position: 'absolute', overflow: 'hidden', padding: '0.16em 0.12em 0.2em', margin: '-0.16em -0.12em -0.2em', ...style}}>
      <div style={{transform: `translateY(${mv(f, at, at + dur, 125, 0)}%)`}}>{children}</div>
    </div>
  );
};

// Real telescopic motion: everything above the collar slides along the boom's own axis, behind the outer section.
type Boom = {ar: number; up: [number, number][]; axis: [number, number]};
export const BOOMS: Record<string, Boom> = {
  '05_white_full_reach.png': {ar: 735 / 1400, axis: [0.223, -0.975], up: [[0, 0], [735, 0], [735, 486], [365, 486], [300, 505], [0, 505]]},
  '06_white_boom_up.png': {ar: 890 / 1400, axis: [-0.338, -0.941], up: [[0, 0], [890, 0], [890, 311], [530, 311], [505, 316], [455, 328], [0, 328]]},
  '08_yellow_front.png': {ar: 1197 / 1400, axis: [0.383, -0.924], up: [[0, 0], [1197, 0], [1197, 424], [530, 424], [488, 404], [0, 404]]},
};
// ext: 0 = as photographed, negative = retracted by that many source pixels (of 1400)
export const Lift: React.FC<{name: string; h: number; x: number; y: number; ext: number; grade?: string; shadow?: number; flip?: boolean}> = ({name, h, x, y, ext, grade = 'none', shadow = 0.6, flip}) => {
  const b = BOOMS[name], w = h * b.ar, k = h / 1400, pt = (p: [number, number]) => `${p[0] * k}px ${p[1] * k}px`;
  const low = [...b.up.slice(2)].reverse(); // collar line, left to right
  const lower = `polygon(${[...low.map(pt), `${w}px ${h}px`, `0px ${h}px`].join(',')})`;
  const upper = `polygon(${b.up.map(pt).join(',')})`;
  const img: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: w, height: h};
  return (
    <div style={{position: 'absolute', left: x - w / 2, top: y - h, width: w, height: h, transform: flip ? 'scaleX(-1)' : undefined}}>
      <div style={{position: 'absolute', left: '2%', right: '2%', bottom: -h * 0.015, height: Math.min(h * 0.16, w * 0.2), borderRadius: '50%', background: `radial-gradient(closest-side, rgba(3,10,30,${shadow * 0.8}), rgba(3,10,30,0))`}} />
      <Img src={src(name)} style={{...img, top: h * 0.018, opacity: shadow, filter: `brightness(0) blur(${h * 0.012}px)`, WebkitMaskImage: 'linear-gradient(0deg, #000 0%, #000 12%, transparent 26%)', maskImage: 'linear-gradient(0deg, #000 0%, #000 12%, transparent 26%)'}} />
      <div style={{filter: grade, position: 'absolute', inset: 0}}>
        <div style={{position: 'absolute', inset: 0, transform: `translate(${b.axis[0] * ext * k}px, ${b.axis[1] * ext * k}px)`}}><Img src={src(name)} style={{...img, clipPath: upper}} /></div>
        <Img src={src(name)} style={{...img, clipPath: lower}} />
      </div>
    </div>
  );
};
