// Shared building blocks: fonts, palette, easing, 3D extruded type, blueprint grid, photo layers.
import React from 'react';
import {Img, staticFile, interpolate, Easing, spring, useVideoConfig, continueRender, delayRender} from 'remotion';

export const W = 1080, H = 1350, FPS = 30;
// Aerial Infra brand colours, taken from the fleet livery: royal-blue chassis and outriggers, white bodies,
// safety-yellow / black hazard striping. 'orange*' keys are the accent slot and now carry safety yellow.
export const C = {
  navy: '#0A1C44', navy2: '#102C66', cyan: '#9CC8FF', white: '#FFFFFF', ink: '#0A1226', gold: '#FFC83D',
  blue: '#1F55D0', blueLight: '#4F8BF2', blueDeep: '#0B2A78', blueSide: '#16409F',
  orange: '#F7CB15', orangeLight: '#FFE066', orangeDeep: '#8F7000',
};
export const HAZARD = `repeating-linear-gradient(-45deg, ${'#F7CB15'} 0 22px, #111 22px 44px)`;
export const DISPLAY = 'InterDisplay', MONO = 'JBMono';

const fontHandle = typeof document !== 'undefined' ? delayRender('fonts') : null;
if (typeof document !== 'undefined') {
  const faces = [
    new FontFace(DISPLAY, `url(${staticFile('fonts/InterDisplay-Black.otf')})`, {weight: '900'}),
    new FontFace(DISPLAY, `url(${staticFile('fonts/InterDisplay-Bold.otf')})`, {weight: '700'}),
    new FontFace(DISPLAY, `url(${staticFile('fonts/InterDisplay-SemiBold.otf')})`, {weight: '600'}),
    new FontFace(DISPLAY, `url(${staticFile('fonts/InterDisplay-Medium.otf')})`, {weight: '500'}),
    new FontFace(MONO, `url(${staticFile('fonts/jetbrains-mono-latin-700-normal.woff2')})`, {weight: '700'}),
    new FontFace(MONO, `url(${staticFile('fonts/jetbrains-mono-latin-500-normal.woff2')})`, {weight: '500'}),
  ];
  Promise.all(faces.map((f) => f.load().then((l) => (document as any).fonts.add(l)))).then(() => fontHandle !== null && continueRender(fontHandle));
}

export const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
export const ease = (f: number, a: number, b: number, from = 0, to = 1, e = Easing.bezier(0.22, 1, 0.36, 1)) =>
  interpolate(f, [a, b], [from, to], {...clamp, easing: e});
export const easeIn = (f: number, a: number, b: number, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], {...clamp, easing: Easing.bezier(0.55, 0, 0.75, 0.2)});
export const useSpring = (frame: number, delay = 0, damping = 13, mass = 0.8) => {
  const {fps} = useVideoConfig();
  return spring({frame: frame - delay, fps, config: {damping, mass, stiffness: 120}});
};

// Solid 3D type: stacked offset layers for the sides, gradient face, soft cast shadow.
export const Extruded: React.FC<{
  text: string; size: number; face?: [string, string]; side?: [string, string]; depth?: number;
  style?: React.CSSProperties; tracking?: number; weight?: number;
}> = ({text, size, face = [C.blueLight, C.blue], side = [C.blueSide, C.blueDeep], depth, style, tracking = -0.04, weight = 900}) => {
  const d = depth ?? Math.round(size * 0.075);
  const shadows: string[] = [];
  const mix = (a: string, b: string, t: number) => {
    const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
    const ch = (s: number) => Math.round(((pa >> s) & 255) * (1 - t) + ((pb >> s) & 255) * t);
    return `rgb(${ch(16)},${ch(8)},${ch(0)})`;
  };
  for (let i = 1; i <= d; i++) shadows.push(`${(i * 0.45).toFixed(2)}px ${i}px 0 ${mix(side[0], side[1], i / d)}`);
  shadows.push(`${d * 0.6}px ${d * 1.6}px ${d * 1.4}px rgba(0,0,0,0.35)`);
  return (
    <div style={{position: 'relative', fontFamily: DISPLAY, fontWeight: weight, fontSize: size, lineHeight: 0.9, letterSpacing: `${tracking}em`, whiteSpace: 'nowrap', ...style}}>
      <span style={{position: 'absolute', inset: 0, color: side[0], textShadow: shadows.join(',')}}>{text}</span>
      <span style={{position: 'relative', backgroundImage: `linear-gradient(180deg, ${face[0]} 0%, ${face[1]} 100%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}}>{text}</span>
    </div>
  );
};

export const Photo: React.FC<{src: string; pos?: string; style?: React.CSSProperties}> = ({src, pos = '50% 50%', style}) => (
  <Img src={staticFile(src)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, ...style}} />
);

export const BlueprintGrid: React.FC<{opacity?: number; offset?: number}> = ({opacity = 1, offset = 0}) => (
  <div style={{position: 'absolute', inset: -200, opacity, transform: `translateY(${offset % 45}px)`,
    backgroundColor: C.navy,
    backgroundImage: `linear-gradient(rgba(156,200,255,0.16) 2px, transparent 2px), linear-gradient(90deg, rgba(156,200,255,0.16) 2px, transparent 2px),
      linear-gradient(rgba(156,200,255,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(156,200,255,0.07) 1px, transparent 1px)`,
    backgroundSize: '225px 225px, 225px 225px, 45px 45px, 45px 45px'}} />
);

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.55}) => (
  <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,${strength}) 100%)`}} />
);

export const Label: React.FC<{children: React.ReactNode; style?: React.CSSProperties; color?: string; size?: number}> = ({children, style, color = C.white, size = 30}) => (
  <div style={{fontFamily: MONO, fontWeight: 700, fontSize: size, letterSpacing: '0.14em', color, textTransform: 'uppercase', ...style}}>{children}</div>
);
