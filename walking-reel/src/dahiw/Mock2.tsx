import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {SERIF} from '../theme';
import {ANTON} from '../series/kit2';
import {GROT} from '../ads/extras';

/** Option stills for the dahi ending: "Wanna know the best way to eat dahi?" on her sides, and "comment DAHI" behind her. */
const INK = '#141414';
const W = '#FFFFFF';
const GREEN = '#3FAE5A';
const glow = '0 0 40px rgba(255,255,255,0.9), 0 0 14px rgba(255,255,255,0.8)';
const dark = '0 4px 24px rgba(0,0,0,0.55), 0 1px 3px rgba(0,0,0,0.5)';

const Bg: React.FC<{src: string}> = ({src}) => <Img src={staticFile(src)} style={{position: 'absolute', width: 1920, height: 1080}} />;
const Cut: React.FC = () => <Img src={staticFile('dahiw/mock/end_cut.png')} style={{position: 'absolute', width: 1920, height: 1080}} />;

/** W1: dark ink, mixed type, split left / right. */
const W1: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/wanna.png" />
    <div style={{position: 'absolute', left: 70, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 130, lineHeight: 0.95, color: INK, textShadow: glow}}>Wanna</span>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 96, lineHeight: 1, color: INK, letterSpacing: -2, textShadow: glow}}>know the</span>
    </div>
    <div style={{position: 'absolute', left: 1300, top: 250, display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
      <span style={{fontFamily: ANTON, fontSize: 210, lineHeight: 0.9, color: INK}}>BEST</span>
      <span style={{fontFamily: ANTON, fontSize: 210, lineHeight: 0.9, color: INK}}>WAY</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 92, lineHeight: 1.05, color: INK, marginTop: 8}}>to eat dahi?</span>
    </div>
  </AbsoluteFill>
);

/** W2: white, cinematic - soft dark edges so the white type pops. */
const W2: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/wanna.png" />
    <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 32%, rgba(0,0,0,0) 68%, rgba(0,0,0,0.5) 100%)'}} />
    <div style={{position: 'absolute', left: 80, top: 330, display: 'flex', flexDirection: 'column'}}>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 104, lineHeight: 1, color: W, letterSpacing: -2, textShadow: dark}}>Wanna</span>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 104, lineHeight: 1, color: W, letterSpacing: -2, textShadow: dark}}>know</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 96, lineHeight: 1.05, color: W, textShadow: dark}}>the</span>
    </div>
    <div style={{position: 'absolute', right: 80, top: 260, display: 'flex', flexDirection: 'column', alignItems: 'flex-end'}}>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 110, lineHeight: 1, color: W, textShadow: dark}}>best way</span>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 64, lineHeight: 1.1, color: W, letterSpacing: -1, textShadow: dark}}>to eat</span>
      <span style={{fontFamily: ANTON, fontSize: 230, lineHeight: 0.92, color: W, textShadow: dark}}>DAHI?</span>
    </div>
  </AbsoluteFill>
);

/** W3: ink type with a green highlight on DAHI. */
const W3: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/wanna.png" />
    <div style={{position: 'absolute', left: 80, top: 360, display: 'flex', flexDirection: 'column'}}>
      <span style={{fontFamily: GROT, fontWeight: 600, fontSize: 64, lineHeight: 1.1, color: INK, textShadow: glow}}>Wanna know</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 140, lineHeight: 0.95, color: INK, textShadow: glow}}>the best</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 140, lineHeight: 0.95, color: INK, textShadow: glow}}>way</span>
    </div>
    <div style={{position: 'absolute', left: 1290, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 80, lineHeight: 1, color: INK, letterSpacing: -1.5}}>to eat</span>
      <span style={{position: 'relative', fontFamily: ANTON, fontSize: 240, lineHeight: 1, color: INK, marginTop: 6}}>
        <span style={{position: 'absolute', left: -14, right: -14, top: '46%', height: '42%', background: GREEN, opacity: 0.85, borderRadius: 6, zIndex: 0}} />
        <span style={{position: 'relative'}}>DAHI?</span>
      </span>
    </div>
  </AbsoluteFill>
);

const Split: React.FC<{size: number; top: number; style: React.CSSProperties}> = ({size, top, style}) => (
  <>
    <div style={{position: 'absolute', right: 1920 - 860, top, display: 'flex'}}>
      <span style={{fontFamily: ANTON, fontSize: size, lineHeight: 1, letterSpacing: 6, ...style}}>DA</span>
    </div>
    <div style={{position: 'absolute', left: 1080, top, display: 'flex'}}>
      <span style={{fontFamily: ANTON, fontSize: size, lineHeight: 1, letterSpacing: 6, ...style}}>HI</span>
    </div>
  </>
);

/** C1: giant black DAHI behind her, "comment" in front. */
const C1: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/end.png" />
    <Split size={560} top={60} style={{color: INK}} />
    <Cut />
    <div style={{position: 'absolute', left: 150, top: 640}}>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 140, color: INK, textShadow: glow}}>comment</span>
    </div>
  </AbsoluteFill>
);

/** C2: outlined DAHI behind her, solid "COMMENT" tag in front. */
const C2: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/end.png" />
    <Split size={560} top={60} style={{color: 'transparent', WebkitTextStroke: `10px ${INK}`}} />
    <Cut />
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 150, display: 'flex', justifyContent: 'center'}}>
      <span style={{padding: '14px 36px', background: INK, color: W, fontFamily: GROT, fontWeight: 800, fontSize: 56, letterSpacing: 10, borderRadius: 8}}>COMMENT</span>
    </div>
  </AbsoluteFill>
);

/** C3: green DAHI behind her, ink "comment" in serif. */
const C3: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/end.png" />
    <Split size={560} top={60} style={{color: GREEN, textShadow: '0 20px 50px rgba(0,0,0,0.25)'}} />
    <Cut />
    <div style={{position: 'absolute', left: 120, top: 640, display: 'flex', flexDirection: 'column'}}>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 120, lineHeight: 1, color: INK, textShadow: glow}}>comment</span>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 40, color: INK, textShadow: glow}}>& I&apos;ll send it to you</span>
    </div>
  </AbsoluteFill>
);

/** E-options: small "comment" on top, big bold DAHI behind her. */
const Top: React.FC<{color: string; serif?: boolean; shadow?: string}> = ({color, serif, shadow}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: 28, display: 'flex', justifyContent: 'center'}}>
    <span style={serif ? {fontFamily: SERIF, fontStyle: 'italic', fontSize: 72, color, textShadow: shadow} : {fontFamily: GROT, fontWeight: 700, fontSize: 44, letterSpacing: 14, color, textShadow: shadow}}>{serif ? 'comment' : 'COMMENT'}</span>
  </div>
);
const Big: React.FC<{top: number; size: number; style: React.CSSProperties}> = ({top, size, style}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top, display: 'flex', justifyContent: 'center'}}>
    <span style={{fontFamily: ANTON, fontSize: size, lineHeight: 1, letterSpacing: 24, ...style}}>DAHI</span>
  </div>
);
const edges = 'linear-gradient(90deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 32%, rgba(0,0,0,0) 68%, rgba(0,0,0,0.5) 100%)';
const E1: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/end.png" />
    <AbsoluteFill style={{background: edges}} />
    <Big top={110} size={620} style={{color: W, textShadow: '0 10px 40px rgba(0,0,0,0.35)'}} />
    <Cut />
    <Top color={W} serif shadow={dark} />
  </AbsoluteFill>
);
const E2: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/end.png" />
    <Big top={110} size={620} style={{color: INK}} />
    <Cut />
    <Top color={INK} shadow={glow} />
  </AbsoluteFill>
);
const E3: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/end.png" />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.0) 40%, rgba(0,0,0,0.35) 100%)'}} />
    <Big top={300} size={760} style={{color: W, textShadow: '0 14px 50px rgba(0,0,0,0.45)'}} />
    <Cut />
    <Top color={INK} serif shadow={glow} />
  </AbsoluteFill>
);
const E4: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahiw/mock/end.png" />
    <AbsoluteFill style={{background: edges}} />
    <Big top={110} size={620} style={{color: 'transparent', WebkitTextStroke: `12px ${W}`, textShadow: '0 8px 30px rgba(0,0,0,0.3)'}} />
    <Cut />
    <Top color={W} shadow={dark} />
  </AbsoluteFill>
);

export const DahiMock2: React.FC<{v: string}> = ({v}) =>
  v === 'w1' ? <W1 /> : v === 'w2' ? <W2 /> : v === 'w3' ? <W3 /> : v === 'c1' ? <C1 /> : v === 'c2' ? <C2 /> : v === 'e1' ? <E1 /> : v === 'e2' ? <E2 /> : v === 'e3' ? <E3 /> : v === 'e4' ? <E4 /> : <C3 />;
