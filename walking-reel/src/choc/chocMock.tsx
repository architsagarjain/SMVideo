import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {SERIF} from '../theme';
import {ANTON} from '../series/kit2';
import {GROT} from '../ads/extras';

/** Option stills: "21 g sugar per 100 g" (S1-S3) and "Higher cacao % ≠ fewer calories" (M1-M3). 1080x1920. */
const INK = '#141414';
const COCOA = '#3B2418';
const CREAM = '#F6F1EA';
const RED = '#E5484D';
const GREEN = '#2E9E5B';
const glow = '0 0 36px rgba(255,255,255,0.95), 0 0 12px rgba(255,255,255,0.85)';

const Her: React.FC<{src: string}> = ({src}) => <Img src={staticFile(src)} style={{position: 'absolute', width: 1080, height: 1920}} />;

/** A chocolate square with a bevel; `sugar` turns it into a white sugar-coloured square. */
const Sq: React.FC<{sugar?: boolean; size: number}> = ({sugar, size}) => (
  <div style={{width: size, height: size, borderRadius: 6, background: sugar ? 'linear-gradient(145deg, #FFFFFF, #ECE7DF)' : 'linear-gradient(145deg, #6B4430, #3A2216)',
    boxShadow: sugar ? 'inset -3px -4px 6px rgba(0,0,0,0.10), inset 3px 3px 4px rgba(255,255,255,0.9)' : 'inset -4px -5px 8px rgba(0,0,0,0.45), inset 3px 3px 5px rgba(255,255,255,0.18)'}} />
);

/** S1: the nutrition label, with the sugar row circled. */
const S1: React.FC = () => (
  <AbsoluteFill style={{background: CREAM}}>
    <Img src={staticFile('choc/packs/choc_9.png')} style={{position: 'absolute', left: 290, top: 170, width: 500, height: 500, objectFit: 'contain', rotate: '-4deg'}} />
    <div style={{position: 'absolute', left: 120, right: 120, top: 720, background: '#FFFFFF', border: `5px solid ${INK}`, padding: '28px 36px', boxShadow: '0 30px 60px -30px rgba(0,0,0,0.4)'}}>
      <div style={{fontFamily: GROT, fontWeight: 800, fontSize: 56, color: INK, letterSpacing: -1}}>Nutrition Information</div>
      <div style={{fontFamily: GROT, fontWeight: 600, fontSize: 30, color: '#555', borderBottom: `10px solid ${INK}`, paddingBottom: 12}}>Per 100 g</div>
      {[0.8, 0.6, 0.7].map((w, i) => (
        <div key={i} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '20px 0', borderBottom: '2px solid #D8D2C8'}}>
          <div style={{width: `${w * 60}%`, height: 20, borderRadius: 10, background: '#E6E1D8'}} />
          <div style={{width: 90, height: 20, borderRadius: 10, background: '#E6E1D8'}} />
        </div>
      ))}
      <div style={{position: 'relative', display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', padding: '22px 0', borderBottom: '2px solid #D8D2C8'}}>
        <div style={{position: 'absolute', left: -18, right: -18, top: 8, bottom: 8, background: '#FFE36E', opacity: 0.7, borderRadius: 6}} />
        <span style={{position: 'relative', fontFamily: GROT, fontWeight: 800, fontSize: 54, color: INK}}>of which Sugars</span>
        <span style={{position: 'relative', fontFamily: ANTON, fontSize: 84, color: RED}}>21 g</span>
      </div>
      {[0.5, 0.65].map((w, i) => (
        <div key={i} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '20px 0', borderBottom: i === 0 ? '2px solid #D8D2C8' : 'none'}}>
          <div style={{width: `${w * 60}%`, height: 20, borderRadius: 10, background: '#E6E1D8'}} />
          <div style={{width: 90, height: 20, borderRadius: 10, background: '#E6E1D8'}} />
        </div>
      ))}
    </div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1450, display: 'flex', justifyContent: 'center'}}>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 64, color: COCOA}}>≈ 5 teaspoons of sugar per 100 g</span>
    </div>
  </AbsoluteFill>
);

/** S2: a 100-square chocolate bar where 21 squares are sugar. */
const S2: React.FC = () => (
  <AbsoluteFill style={{background: CREAM}}>
    <div style={{position: 'absolute', left: 0, right: 0, top: 230, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <span style={{fontFamily: ANTON, fontSize: 220, lineHeight: 0.95, color: INK}}>21 g</span>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 56, color: COCOA, letterSpacing: -1}}>of every 100 g is sugar</span>
    </div>
    <div style={{position: 'absolute', left: 140, top: 640, width: 800, padding: 26, borderRadius: 24, background: '#2A170E', boxShadow: '0 40px 70px -30px rgba(0,0,0,0.6)', display: 'grid', gridTemplateColumns: 'repeat(10, 1fr)', gap: 10}}>
      {Array.from({length: 100}).map((_, i) => (
        <Sq key={i} sugar={i < 21} size={66} />
      ))}
    </div>
    <div style={{position: 'absolute', left: 140, top: 1500, display: 'flex', gap: 40}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
        <Sq sugar size={40} />
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 36, color: INK}}>Sugar</span>
      </div>
      <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
        <Sq size={40} />
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 36, color: INK}}>Everything else</span>
      </div>
    </div>
  </AbsoluteFill>
);

/** S3: stays on her - big number on the wall with the pack beside it. */
const S3: React.FC = () => (
  <AbsoluteFill>
    <Her src="choc/mock/her80.png" />
    <div style={{position: 'absolute', left: 90, top: 250, display: 'flex', alignItems: 'center', gap: 30}}>
      <Img src={staticFile('choc/packs/choc_9.png')} style={{width: 300, height: 300, objectFit: 'contain', filter: 'drop-shadow(0 18px 24px rgba(0,0,0,0.3))'}} />
      <div style={{display: 'flex', flexDirection: 'column'}}>
        <span style={{fontFamily: ANTON, fontSize: 250, lineHeight: 0.9, color: INK, textShadow: glow}}>21 g</span>
        <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 70, color: INK, textShadow: glow}}>sugar per 100 g</span>
      </div>
    </div>
  </AbsoluteFill>
);

/** M1: no box - big type on the wall above her. */
const M1: React.FC = () => (
  <AbsoluteFill>
    <Her src="choc/mock/her92.png" />
    <div style={{position: 'absolute', left: 0, right: 0, top: 200, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 92, color: INK, letterSpacing: -2, textShadow: glow}}>Higher cacao %</span>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 200, lineHeight: 1, color: RED, textShadow: glow}}>≠</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 120, lineHeight: 1, color: INK, textShadow: glow}}>fewer calories</span>
    </div>
  </AbsoluteFill>
);

/** A small chocolate bar (3 x 5 squares). */
const Bar: React.FC = () => (
  <div style={{padding: 14, borderRadius: 16, background: '#2A170E', display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 8, boxShadow: '0 30px 50px -24px rgba(0,0,0,0.55)'}}>
    {Array.from({length: 15}).map((_, i) => (
      <Sq key={i} size={74} />
    ))}
  </div>
);

/** M2: side-by-side - 70% vs 85% with calories per 100 g. */
const M2: React.FC = () => (
  <AbsoluteFill style={{background: CREAM}}>
    <div style={{position: 'absolute', left: 0, right: 0, top: 200, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 84, color: INK, letterSpacing: -2}}>Higher cacao %</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 92, color: COCOA}}><span style={{color: RED, fontStyle: 'normal', fontFamily: GROT, fontWeight: 800}}>≠ </span>fewer calories</span>
    </div>
    {[{p: '70%', k: '≈ 580'}, {p: '85%', k: '≈ 600'}].map((x, i) => (
      <div key={x.p} style={{position: 'absolute', left: i === 0 ? 120 : 600, top: 560, width: 360, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26}}>
        <span style={{fontFamily: ANTON, fontSize: 110, color: INK}}>{x.p}</span>
        <Bar />
        <span style={{fontFamily: ANTON, fontSize: 96, color: RED, lineHeight: 1}}>{x.k}</span>
        <span style={{fontFamily: GROT, fontWeight: 700, fontSize: 34, color: '#6F6458'}}>kcal per 100 g</span>
      </div>
    ))}
    <div style={{position: 'absolute', left: 0, right: 0, top: 1600, display: 'flex', justifyContent: 'center'}}>
      <span style={{fontFamily: GROT, fontWeight: 600, fontSize: 28, color: '#8A7F72'}}>Source: USDA FoodData Central</span>
    </div>
  </AbsoluteFill>
);

/** M3: myth / fact card on dark cocoa. */
const M3: React.FC = () => (
  <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 50% 30%, #4A2E20, #1E120B)'}}>
    <div style={{position: 'absolute', left: 100, right: 100, top: 420, display: 'flex', flexDirection: 'column', gap: 26}}>
      <span style={{alignSelf: 'flex-start', padding: '10px 26px', borderRadius: 10, background: RED, fontFamily: GROT, fontWeight: 800, fontSize: 44, letterSpacing: 6, color: '#FFFFFF'}}>MYTH</span>
      {['Higher cacao %', '= fewer calories'].map((l) => (
        <div key={l} style={{position: 'relative', alignSelf: 'flex-start'}}>
          <span style={{fontFamily: GROT, fontWeight: 800, fontSize: 96, lineHeight: 1.1, color: '#FFFFFF', letterSpacing: -2, opacity: 0.85}}>{l}</span>
          <div style={{position: 'absolute', left: -8, right: -8, top: '50%', height: 10, background: RED, rotate: '-2deg', borderRadius: 5}} />
        </div>
      ))}
      <span style={{alignSelf: 'flex-start', marginTop: 70, padding: '10px 26px', borderRadius: 10, background: GREEN, fontFamily: GROT, fontWeight: 800, fontSize: 44, letterSpacing: 6, color: '#FFFFFF'}}>FACT</span>
      <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 92, lineHeight: 1.1, color: '#F3E6D8'}}>Calories stay about the same — around 600 per 100 g.</span>
    </div>
  </AbsoluteFill>
);

export const ChocMock: React.FC<{v: string}> = ({v}) =>
  v === 's1' ? <S1 /> : v === 's2' ? <S2 /> : v === 's3' ? <S3 /> : v === 'm1' ? <M1 /> : v === 'm2' ? <M2 /> : <M3 />;
