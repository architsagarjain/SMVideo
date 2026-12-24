// V2 building blocks: type system, palette, plate, grounded machine. One layout for every scene.
import React from 'react';
import {AbsoluteFill, Img, staticFile, continueRender, delayRender} from 'remotion';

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
  <div style={{fontFamily: HEAD, fontWeight: 900, fontSize: size, lineHeight: 0.78, letterSpacing: '-0.012em', color, whiteSpace: 'nowrap', fontFeatureSettings: '"lnum","tnum" 0', ...style}}>{children}</div>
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
