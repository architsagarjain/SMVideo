import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {SERIF} from '../theme';
import {ANTON} from '../series/kit2';
import {GROT} from '../ads/extras';

/** 9:16 dahi reel option stills: hook H1-H3 ("...the WRONG way?") and score S1-S3. */
const INK = '#141414';
const W = '#FFFFFF';
const RED = '#D93A31';
const glow = '0 0 34px rgba(255,255,255,0.95), 0 0 10px rgba(255,255,255,0.85)';
const dark = '0 4px 24px rgba(0,0,0,0.55), 0 1px 3px rgba(0,0,0,0.5)';
const Bg: React.FC<{src: string}> = ({src}) => <Img src={staticFile(src)} style={{position: 'absolute', width: 1080, height: 1920}} />;

/** H1: editorial stack on the empty wall above her. */
const H1: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahi/mock/hook.png" />
    <div style={{position: 'absolute', left: 0, right: 0, top: 250, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 52, color: INK, textShadow: glow}}>Eating your dahi</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 84, lineHeight: 1, color: INK, textShadow: glow}}>the</span>
      <div style={{display: 'flex', gap: 26, alignItems: 'baseline'}}>
        <span style={{fontFamily: ANTON, fontSize: 200, lineHeight: 1, color: RED}}>WRONG</span>
        <span style={{fontFamily: ANTON, fontSize: 200, lineHeight: 1, color: INK}}>WAY?</span>
      </div>
    </div>
  </AbsoluteFill>
);

/** H2: giant WRONG behind her head, "way?" in front. */
const H2: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahi/mock/hook.png" />
    <div style={{position: 'absolute', left: 0, right: 0, top: 380, display: 'flex', justifyContent: 'center'}}>
      <span style={{fontFamily: ANTON, fontSize: 400, lineHeight: 1, color: INK, letterSpacing: 6}}>WRONG</span>
    </div>
    <Img src={staticFile('dahi/mock/hook_cut.png')} style={{position: 'absolute', width: 1080, height: 1920}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 250, display: 'flex', justifyContent: 'center'}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 50, letterSpacing: 12, color: INK, textShadow: glow}}>EATING YOUR DAHI THE</span>
    </div>
    <div style={{position: 'absolute', right: 70, top: 960}}>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 140, color: INK, textShadow: glow}}>way?</span>
    </div>
  </AbsoluteFill>
);

/** H3: minimal, white, top-left with soft dark top edge. */
const H3: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahi/mock/hook.png" />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 38%)'}} />
    <div style={{position: 'absolute', left: 80, top: 230, display: 'flex', flexDirection: 'column'}}>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 80, lineHeight: 1, color: W, textShadow: dark}}>you&apos;re eating it the</span>
      <span style={{fontFamily: ANTON, fontSize: 210, lineHeight: 1, color: W, textShadow: dark}}>WRONG WAY?</span>
    </div>
  </AbsoluteFill>
);

/** S1: big white score bottom-right of the video, small label (like the 16:9 video). */
const S1: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahi/mock/score.png" />
    <div style={{position: 'absolute', left: 0, right: 0, top: 460, height: 300, background: 'linear-gradient(to top, rgba(0,0,0,0.5), rgba(0,0,0,0))'}} />
    <div style={{position: 'absolute', right: 56, top: 540, display: 'flex', flexDirection: 'column', alignItems: 'flex-end'}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 28, letterSpacing: 4, color: 'rgba(255,255,255,0.85)'}}>SCORE</span>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 6}}>
        <span style={{fontFamily: ANTON, fontSize: 170, lineHeight: 1, color: W}}>10</span>
        <span style={{fontFamily: ANTON, fontSize: 70, color: 'rgba(255,255,255,0.65)'}}>/10</span>
      </div>
    </div>
  </AbsoluteFill>
);

/** S2: black round badge sitting on the seam between video and her. */
const S2: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahi/mock/score.png" />
    <div style={{position: 'absolute', right: 60, top: 640, width: 240, height: 240, borderRadius: '50%', background: INK, border: '6px solid #FFFFFF', boxShadow: '0 20px 40px -14px rgba(0,0,0,0.6)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
      <span style={{fontFamily: ANTON, fontSize: 120, lineHeight: 0.95, color: W}}>10</span>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 28, letterSpacing: 4, color: 'rgba(255,255,255,0.75)'}}>OUT OF 10</span>
    </div>
  </AbsoluteFill>
);

/** S3: score on the wall beside her, big black type. */
const S3: React.FC = () => (
  <AbsoluteFill>
    <Bg src="dahi/mock/score.png" />
    <div style={{position: 'absolute', left: 820, top: 900, display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
      <span style={{fontFamily: ANTON, fontSize: 190, lineHeight: 0.9, color: INK, textShadow: glow}}>10</span>
      <span style={{fontFamily: ANTON, fontSize: 80, lineHeight: 1, color: 'rgba(20,20,20,0.5)'}}>/10</span>
    </div>
  </AbsoluteFill>
);

export const Dahi916Mock: React.FC<{v: string}> = ({v}) =>
  v === 'h1' ? <H1 /> : v === 'h2' ? <H2 /> : v === 'h3' ? <H3 /> : v === 's1' ? <S1 /> : v === 's2' ? <S2 /> : <S3 />;
