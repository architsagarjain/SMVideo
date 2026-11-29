import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ANTON} from '../series/kit2';
import {GROT} from '../ads/extras';

/** Still mock-ups for the dahi 16:9 redesign: framing/grade, B-roll title, three score styles. */
const W = '#FFFFFF';
const INK = '#141414';
const GREEN = '#3FAE5A';
const shade = 'linear-gradient(to top, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.0) 38%)';

const Frame: React.FC<{src: string; children?: React.ReactNode}> = ({src, children}) => (
  <AbsoluteFill>
    <Img src={staticFile(src)} style={{width: 1920, height: 1080}} />
    {children}
  </AbsoluteFill>
);
const Sub: React.FC<{text: string}> = ({text}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 70, display: 'flex', justifyContent: 'center'}}>
    <span style={{fontFamily: GROT, fontWeight: 600, fontSize: 44, color: W, textShadow: '0 2px 10px rgba(0,0,0,0.6)'}}>{text}</span>
  </div>
);

/** Full-screen B-roll with a quiet editorial title, bottom-left. */
const BrollTitle: React.FC = () => (
  <Frame src="dahiw/mock/broll.png">
    <AbsoluteFill style={{background: shade}} />
    <div style={{position: 'absolute', left: 96, bottom: 92, display: 'flex', flexDirection: 'column', gap: 10}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 26, letterSpacing: 6, color: 'rgba(255,255,255,0.8)'}}>02 / 05</span>
        <div style={{width: 60, height: 2, background: 'rgba(255,255,255,0.6)'}} />
      </div>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 76, lineHeight: 1, color: W, letterSpacing: -1.5, textShadow: '0 2px 14px rgba(0,0,0,0.35)'}}>Dahi + bhuna jeera</span>
    </div>
  </Frame>
);

/** (a) Corner score: large number bottom-left, small label. */
const ScoreA: React.FC = () => (
  <Frame src="dahiw/mock/her.png">
    <AbsoluteFill style={{background: 'linear-gradient(to top right, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 45%)'}} />
    <div style={{position: 'absolute', left: 96, bottom: 120, display: 'flex', flexDirection: 'column', gap: 0}}>
      <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 24, letterSpacing: 6, color: 'rgba(255,255,255,0.85)'}}>BHUNA JEERA</span>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 8}}>
        <span style={{fontFamily: ANTON, fontSize: 200, lineHeight: 1, color: W}}>10</span>
        <span style={{fontFamily: ANTON, fontSize: 80, color: 'rgba(255,255,255,0.65)'}}>/10</span>
      </div>
    </div>
    <Sub text="10 on 10 for gut health." />
  </Frame>
);

/** (b) Meter: compact dark lower-third with a 10-segment bar. */
const ScoreB: React.FC = () => (
  <Frame src="dahiw/mock/her.png">
    <div style={{position: 'absolute', left: 96, bottom: 150, padding: '22px 28px', borderRadius: 18, background: 'rgba(18,14,10,0.72)', display: 'flex', flexDirection: 'column', gap: 14, width: 470}}>
      <div style={{display: 'flex', alignItems: 'baseline', justifyContent: 'space-between'}}>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 34, color: W}}>Bhuna jeera</span>
        <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 40, color: W}}>10<span style={{color: 'rgba(255,255,255,0.55)', fontSize: 28}}>/10</span></span>
      </div>
      <div style={{display: 'flex', gap: 6}}>
        {Array.from({length: 10}).map((_, i) => (
          <div key={i} style={{flex: 1, height: 12, borderRadius: 3, background: GREEN}} />
        ))}
      </div>
      <span style={{fontFamily: GROT, fontWeight: 600, fontSize: 26, color: 'rgba(255,255,255,0.75)'}}>Gut health</span>
    </div>
    <Sub text="10 on 10 for gut health." />
  </Frame>
);

/** (c) Big number on the wall beside her, black on the light wall. */
const ScoreC: React.FC = () => (
  <Frame src="dahiw/mock/her.png">
    <div style={{position: 'absolute', left: 1330, top: 200, display: 'flex', flexDirection: 'column'}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 6}}>
        <span style={{fontFamily: ANTON, fontSize: 330, lineHeight: 0.9, color: INK}}>10</span>
        <span style={{fontFamily: ANTON, fontSize: 110, color: 'rgba(20,20,20,0.45)'}}>/10</span>
      </div>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 40, color: INK, marginTop: 14}}>Bhuna jeera</span>
      <span style={{fontFamily: GROT, fontWeight: 600, fontSize: 32, color: 'rgba(20,20,20,0.6)'}}>for gut health</span>
    </div>
    <Sub text="10 on 10 for gut health." />
  </Frame>
);

const Before: React.FC = () => <Frame src="dahiw/mock/her_before.png" />;
const After: React.FC = () => <Frame src="dahiw/mock/her.png" />;

export const DahiMock: React.FC<{v: string}> = ({v}) =>
  v === 'before' ? <Before /> : v === 'after' ? <After /> : v === 'broll' ? <BrollTitle /> : v === 'a' ? <ScoreA /> : v === 'b' ? <ScoreB /> : <ScoreC />;
