import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ANTON} from '../series/kit2';
import {GROT} from '../ads/extras';

/** Before/after option stills for the Priya case study (all photos straight). */
const W = '#FFFFFF';
const BG: React.FC = () => (
  <AbsoluteFill>
    <Img src={staticFile('priya/bg_frame.png')} style={{width: 1080, height: 1920, filter: 'blur(26px) brightness(0.45)', scale: '1.1'}} />
  </AbsoluteFill>
);
const Label: React.FC<{text: string; color?: string}> = ({text, color = W}) => (
  <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 40, letterSpacing: 4, color, textShadow: '0 3px 12px rgba(0,0,0,0.7)'}}>{text}</span>
);
const Stat: React.FC<{a: string; b: string; unit: string}> = ({a, b, unit}) => (
  <div style={{display: 'flex', alignItems: 'baseline', gap: 14, padding: '14px 28px', borderRadius: 999, background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)'}}>
    <span style={{fontFamily: ANTON, fontSize: 64, color: 'rgba(255,255,255,0.6)'}}>{a}</span>
    <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 44, color: W}}>→</span>
    <span style={{fontFamily: ANTON, fontSize: 64, color: W}}>{b}</span>
    <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 32, color: 'rgba(255,255,255,0.8)'}}>{unit}</span>
  </div>
);

/** A: full-screen split - before on the left, after on the right, results underneath. */
const A: React.FC = () => (
  <AbsoluteFill style={{background: '#0D0C10'}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: 538, height: 1380, overflow: 'hidden'}}>
      <Img src={staticFile('priya/b1_before.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
    <div style={{position: 'absolute', right: 0, top: 0, width: 538, height: 1380, overflow: 'hidden'}}>
      <Img src={staticFile('priya/b1_after.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
    <div style={{position: 'absolute', left: 538, top: 0, width: 4, height: 1380, background: W}} />
    <div style={{position: 'absolute', left: 40, top: 60}}><Label text="BEFORE" /></div>
    <div style={{position: 'absolute', right: 40, top: 60}}><Label text="AFTER" /></div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1440, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
      <Stat a="72" b="66" unit="kg" />
      <Stat a="34" b="28" unit="in waist" />
    </div>
  </AbsoluteFill>
);

/** B: reference-style, but straight - two clean pairs stacked over a blurred frame of Bhavika, curved arrows. */
const Arrow: React.FC<{x: number; y: number}> = ({x, y}) => (
  <svg width={120} height={70} viewBox="0 0 140 90" style={{position: 'absolute', left: x, top: y}}>
    <path d="M10 70 Q70 -10 128 52" fill="none" stroke={W} strokeWidth={6} strokeLinecap="round" />
    <path d="M110 50 L128 54 L126 34" fill="none" stroke={W} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);
const Ph: React.FC<{src: string; x: number; y: number; w: number; h: number; label: string}> = ({src, x, y, w, h, label}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
    <div style={{width: w, height: h, borderRadius: 18, overflow: 'hidden', border: `4px solid ${W}`, boxShadow: '0 20px 40px -14px rgba(0,0,0,0.7)'}}>
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
    <Label text={label} />
  </div>
);
const B: React.FC = () => (
  <AbsoluteFill>
    <BG />
    <Ph src="priya/b1_before.jpg" x={90} y={150} w={400} h={620} label="BEFORE" />
    <Ph src="priya/b1_after.jpg" x={590} y={150} w={400} h={620} label="AFTER" />
    <Arrow x={480} y={70} />
    <Ph src="priya/b2_before.jpg" x={90} y={930} w={400} h={620} label="BEFORE" />
    <Ph src="priya/b2_after.jpg" x={590} y={930} w={400} h={620} label="AFTER" />
    <Arrow x={480} y={850} />
  </AbsoluteFill>
);

/** C: one big frame with a before/after slider line, big result numbers on top. */
const C: React.FC = () => (
  <AbsoluteFill>
    <BG />
    <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center', gap: 60}}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <span style={{fontFamily: ANTON, fontSize: 130, lineHeight: 1, color: W}}>−6 kg</span>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 32, color: 'rgba(255,255,255,0.8)'}}>72 → 66 kg</span>
      </div>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <span style={{fontFamily: ANTON, fontSize: 130, lineHeight: 1, color: W}}>−6 in</span>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 32, color: 'rgba(255,255,255,0.8)'}}>waist 34 → 28</span>
      </div>
    </div>
    <div style={{position: 'absolute', left: 140, top: 430, width: 800, height: 1200, borderRadius: 30, overflow: 'hidden', border: `5px solid ${W}`, boxShadow: '0 30px 60px -20px rgba(0,0,0,0.8)'}}>
      <Img src={staticFile('priya/b1_before.jpg')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover'}} />
      <div style={{position: 'absolute', left: 400, top: 0, right: 0, bottom: 0, overflow: 'hidden'}}>
        <Img src={staticFile('priya/b1_after.jpg')} style={{position: 'absolute', left: -400, top: 0, width: 800, height: '100%', objectFit: 'cover'}} />
      </div>
      <div style={{position: 'absolute', left: 397, top: 0, width: 6, height: '100%', background: W}} />
      <div style={{position: 'absolute', left: 360, top: 560, width: 80, height: 80, borderRadius: '50%', background: W, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: GROT, fontWeight: 800, fontSize: 34, color: '#111'}}>⇆</div>
      <div style={{position: 'absolute', left: 24, top: 24, padding: '6px 16px', borderRadius: 10, background: 'rgba(0,0,0,0.55)'}}><Label text="BEFORE" /></div>
      <div style={{position: 'absolute', right: 24, top: 24, padding: '6px 16px', borderRadius: 10, background: 'rgba(0,0,0,0.55)'}}><Label text="AFTER" /></div>
    </div>
  </AbsoluteFill>
);

export const PriyaBaMock: React.FC<{v: string}> = ({v}) => (v === 'a' ? <A /> : v === 'b' ? <B /> : <C />);
