// Aerial Infra · 2026 year in review. 30 s, 1080x1350, 30 fps.
// Concept: blueprint-meets-reality on a continuous "climb": every cut moves the camera up, the way a spider
// lift raises its platform. Big extruded numbers sit behind cut-out machines for depth.
import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, interpolate} from 'remotion';
import {HAZARD, W, H, C, DISPLAY, MONO, Extruded, Photo, BlueprintGrid, Vignette, Label, ease, easeIn, useSpring, clamp} from './kit';
import mapData from '../public/map.json';

// scene table [start, end) in frames; neighbours overlap by XF frames for the climb transition
const XF = 10;
export const SCENES = {
  open: [0, 96], growth: [96, 180], fleet: [180, 282], hours: [282, 372], map: [372, 486],
  sites: [486, 585], safety: [585, 675], team: [675, 780], finale: [780, 900],
} as const;
export const DURATION = 900;

// Wraps a scene: enters sliding down from above, leaves sliding down and out (camera climbing up).
const Climb: React.FC<{dur: number; first?: boolean; last?: boolean; children: React.ReactNode}> = ({dur, first, last, children}) => {
  const f = useCurrentFrame();
  const inP = first ? 1 : ease(f, 0, XF + 2);
  const outP = last ? 0 : easeIn(f, dur - 2, dur + XF);
  const y = (1 - inP) * -H * 0.55 + outP * H * 0.55;
  const blur = (1 - inP) * 18 + outP * 18;
  return (
    <AbsoluteFill style={{transform: `translateY(${y}px)`, filter: blur > 0.3 ? `blur(${blur}px)` : undefined, overflow: 'hidden'}}>
      {children}
    </AbsoluteFill>
  );
};

const Scene: React.FC<{k: keyof typeof SCENES; children: React.ReactNode}> = ({k, children}) => {
  const [a, b] = SCENES[k];
  const first = a === 0, last = b === DURATION;
  const from = first ? 0 : a - XF;
  return (
    <Sequence from={from} durationInFrames={b - from + (last ? 0 : XF)} name={k}>
      <Climb dur={b - from} first={first} last={last}>{children}</Climb>
    </Sequence>
  );
};

const Pill: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <div style={{display: 'inline-block', padding: '12px 28px', borderRadius: 40, background: 'rgba(8,18,34,0.78)', backdropFilter: 'blur(6px)', ...style}}>{children}</div>
);

// ---------------------------------------------------------------- 1. Blueprint open
const Open: React.FC = () => {
  const f = useCurrentFrame();
  const draw = ease(f, 2, 46);                       // line drawing rises from the ground up
  const wipe = ease(f, 44, 74, 0, 1, (t) => t * t * (3 - 2 * t));
  const wx = -300 + wipe * (W + 700);                // diagonal reveal edge (top x); bottom edge leads by 300px
  const clipPhoto = `polygon(0 0, ${wx}px 0, ${wx - 300}px ${H}px, 0 ${H}px)`;
  const s = useSpring(f, 52, 12);
  const push = interpolate(f, [0, 110], [1.08, 1.0], clamp);
  return (
    <AbsoluteFill>
      <BlueprintGrid offset={f * 0.6} />
      <AbsoluteFill style={{transform: `scale(${push})`}}>
        <Img src={staticFile('img/hero_line.png')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
          clipPath: `inset(${(1 - draw) * 100}% 0 0 0)`, filter: 'drop-shadow(0 0 6px rgba(140,220,255,0.7))'}} />
        {/* scan line at the drawing edge */}
        <div style={{position: 'absolute', left: 0, right: 0, top: (1 - draw) * H - 2, height: 4, background: C.cyan,
          boxShadow: `0 0 30px 8px ${C.cyan}`, opacity: draw < 1 ? 0.9 : 0}} />
        <AbsoluteFill style={{clipPath: clipPhoto}}><Photo src="img/hero.jpg" /></AbsoluteFill>
      </AbsoluteFill>
      {/* glowing reveal edge */}
      {wipe > 0 && wipe < 1 && (
        <div style={{position: 'absolute', left: wx - 150, top: -50, width: 6, height: H + 100, background: '#fff',
          transform: `skewX(${Math.atan(300 / H) * 57.3}deg)`, transformOrigin: 'top', boxShadow: '0 0 40px 14px rgba(200,240,255,0.9)'}} />
      )}
      {/* 2026, behind the lift */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center',
        transform: `translateY(${(1 - s) * 260}px) scale(${0.9 + 0.1 * s})`, opacity: Math.min(1, s * 1.5)}}>
        <Extruded text="2026" size={330} face={['#FFFFFF', '#DCEBFF']} side={[C.blueSide, C.blueDeep]} />
      </div>
      <AbsoluteFill style={{transform: `scale(${push})`, clipPath: clipPhoto}}><Photo src="img/hero_cut.png" /></AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 150, textAlign: 'center', opacity: ease(f, 66, 80), transform: `translateY(${(1 - ease(f, 66, 84)) * 30}px)`}}>
        <Pill><Label size={32}>The year we went higher</Label></Pill>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2. One word: Growth
const Growth: React.FC = () => {
  const f = useCurrentFrame();
  const word = 'GROWTH';
  const push = interpolate(f, [0, 110], [1.0, 1.07], clamp);
  const pill = useSpring(f, 44, 11);
  return (
    <AbsoluteFill style={{backgroundColor: '#05080F'}}>
      <AbsoluteFill style={{transform: `scale(${push})`}}>
        <Photo src="img/growth.jpg" pos="50% 40%" style={{filter: 'brightness(0.62) saturate(1.1)'}} />
      </AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,8,15,0.55) 0%, transparent 40%, rgba(5,8,15,0.6) 100%)'}} />
      <Label size={30} color={C.cyan} style={{position: 'absolute', top: 210, width: '100%', textAlign: 'center', opacity: ease(f, 4, 16)}}>2026 in one word</Label>
      <div style={{position: 'absolute', top: 290, width: '100%', display: 'flex', justifyContent: 'center', gap: 2}}>
        {word.split('').map((ch, i) => {
          const s = useSpring(f, 8 + i * 3, 12);
          return (
            <div key={i} style={{transform: `translateY(${(1 - s) * 220}px) rotate(${(1 - s) * (i % 2 ? 8 : -8)}deg)`, opacity: Math.min(1, s * 2)}}>
              <Extruded text={ch} size={235} />
            </div>
          );
        })}
      </div>
      <AbsoluteFill style={{transform: `scale(${push})`}}><Photo src="img/growth_cut.png" pos="50% 40%" style={{filter: 'brightness(0.9)'}} /></AbsoluteFill>
      <div style={{position: 'absolute', left: 70, bottom: 170, transform: `scale(${pill})`, transformOrigin: 'left bottom', display: 'flex', alignItems: 'flex-end', gap: 18}}>
        <Extruded text="+8%" size={150} face={['#FFFFFF', '#E4EEFF']} side={[C.blueSide, C.blueDeep]} />
        <Pill style={{marginBottom: 22}}><Label size={24} color={C.cyan} style={{lineHeight: 1.3}}>growth<br />over 2025</Label></Pill>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 3. Fleet: 3 + 2 = 5
const ICON_AR = 600 / 439; // fleet_icon.png height / width
const Fleet: React.FC = () => {
  const f = useCurrentFrame();
  const count = f < 50 ? 3 : 5;
  const flip = useSpring(f, 50, 10);
  const iconW = 200, iconH = 200 * ICON_AR;
  const xs = [0, 1, 2, 3, 4].map((i) => 30 + i * (iconW + 4));
  return (
    <AbsoluteFill>
      <BlueprintGrid offset={f * 0.6} />
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 70%, rgba(80,160,255,0.22), transparent 60%)'}} />
      <Label size={30} color={C.cyan} style={{position: 'absolute', top: 205, width: '100%', textAlign: 'center', opacity: ease(f, 2, 14)}}>Machines in our fleet</Label>
      <div style={{position: 'absolute', top: 270, width: '100%', display: 'flex', justifyContent: 'center',
        transform: count === 5 ? `scale(${0.85 + 0.15 * flip}) rotateX(${(1 - flip) * 70}deg)` : `scale(${ease(f, 0, 14, 0.8, 1)})`, opacity: ease(f, 0, 10)}}>
        <Extruded text={String(count)} size={420} face={count === 5 ? [C.orangeLight, C.orange] : ['#FFFFFF', '#DCEBFF']}
          side={count === 5 ? ['#C9A100', C.orangeDeep] : [C.blueSide, C.blueDeep]} />
      </div>
      {/* ground line */}
      <div style={{position: 'absolute', left: 40, right: 40, top: 1080, height: 2, background: 'rgba(140,220,255,0.5)', transform: `scaleX(${ease(f, 0, 20)})`}} />
      {xs.map((x, i) => {
        const isNew = i >= 3;
        if (!isNew) {
          const p = ease(f, 6 + i * 6, 26 + i * 6);
          return (
            <Img key={i} src={staticFile('img/fleet_icon.png')} style={{position: 'absolute', left: x, top: 1080 - iconW * 0.95, width: iconW,
              clipPath: `inset(${(1 - p) * 100}% 0 0 0)`, filter: 'brightness(0) invert(0.82) sepia(1) hue-rotate(160deg) saturate(3) drop-shadow(0 0 10px rgba(140,220,255,0.8))', opacity: 0.7}} />
          );
        }
        const s = useSpring(f, 40 + (i - 3) * 7, 9, 0.9);
        const land = Math.min(1, s);
        const dust = ease(f, 46 + (i - 3) * 7, 70 + (i - 3) * 7);
        return (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: x - 30, top: 1060, width: iconW + 60, height: 40, borderRadius: '50%',
              border: `3px solid rgba(247,203,21,${0.8 * (1 - dust)})`, transform: `scale(${0.5 + dust * 1.2})`, opacity: dust > 0 ? 1 : 0}} />
            <Img src={staticFile('img/fleet_icon.png')} style={{position: 'absolute', left: x, top: 1080 - iconH - (1 - land) * 700, width: iconW,
              filter: 'drop-shadow(0 18px 14px rgba(0,0,0,0.5))', opacity: s > 0.01 ? 1 : 0}} />
            <div style={{position: 'absolute', left: x + iconW / 2 - 46, top: 1104, width: 92, height: 38, borderRadius: 19, background: C.orange,
              color: C.ink, fontFamily: MONO, fontWeight: 700, fontSize: 20, display: 'flex', alignItems: 'center', justifyContent: 'center',
              transform: `scale(${useSpring(f, 56 + (i - 3) * 7, 10)})`}}>NEW</div>
          </React.Fragment>
        );
      })}
      <Label size={28} color={C.orangeLight} style={{position: 'absolute', top: 1180, width: '100%', textAlign: 'center', opacity: ease(f, 64, 76)}}>+2 joined in 2026</Label>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 4. Hours
const Hours: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(ease(f, 4, 52, 0, 2500, (t) => 1 - Math.pow(1 - t, 3)));
  const real = ease(f, 0, 22);
  const push = interpolate(f, [0, 110], [1.1, 1.0], clamp);
  const dim = ease(f, 30, 58);
  return (
    <AbsoluteFill>
      <BlueprintGrid />
      <AbsoluteFill style={{transform: `scale(${push})`}}>
        <Img src={staticFile('img/hours_line.png')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', opacity: 1 - real}} />
        <Photo src="img/hours.jpg" style={{opacity: real}} />
      </AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(8,24,50,0.45) 0%, transparent 45%)'}} />
      <div style={{position: 'absolute', top: 170, width: '100%', display: 'flex', justifyContent: 'center'}}>
        <Extruded text={`${n.toLocaleString('en-US')}${n >= 2500 ? '+' : ''}`} size={250} face={['#FFFFFF', '#E4EEFF']} side={[C.blueSide, C.blueDeep]} />
      </div>
      <AbsoluteFill style={{transform: `scale(${push})`}}><Photo src="img/hours_cut.png" /></AbsoluteFill>
      {/* dimension line */}
      <div style={{position: 'absolute', top: 450, left: 120, width: 840 * dim, height: 4, background: C.white, boxShadow: '0 2px 10px rgba(0,0,0,0.4)'}} />
      <div style={{position: 'absolute', top: 432, left: 118, width: 4, height: 40, background: C.white, opacity: dim > 0 ? 1 : 0}} />
      <div style={{position: 'absolute', top: 432, left: 118 + 840 * dim, width: 4, height: 40, background: C.white, opacity: dim > 0.98 ? 1 : 0}} />
      <div style={{position: 'absolute', top: 486, width: '100%', textAlign: 'center', opacity: ease(f, 40, 54)}}><Pill><Label size={32}>Hours on site</Label></Pill></div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 5. Map: 4 countries
const PINS: {k: 'dubai' | 'india' | 'nepal' | 'singapore'; c: string; name: string; at: number; side: 'l' | 'r'}[] = [
  {k: 'india', c: 'india', name: 'India', at: 30, side: 'l'},
  {k: 'dubai', c: 'uae', name: 'Dubai', at: 44, side: 'r'},
  {k: 'nepal', c: 'nepal', name: 'Nepal', at: 56, side: 'r'},
  {k: 'singapore', c: 'singapore', name: 'Singapore', at: 68, side: 'l'},
];
const MapScene: React.FC = () => {
  const f = useCurrentFrame();
  const {dots, pins} = mapData as {dots: [number, number, string][]; pins: Record<string, [number, number]>};
  const [hx, hy] = pins.india;
  const zoom = interpolate(f, [0, 125], [1.12, 1.0], clamp);
  const litAt: Record<string, number> = {india: 30, uae: 44, nepal: 56, singapore: 68};
  const n = PINS.filter((p) => f >= p.at + 4).length;
  const num = useSpring(f, 34, 11);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, #133B86 0%, #061433 70%)'}}>
      <AbsoluteFill style={{transform: `scale(${zoom})`, transformOrigin: `${hx}px ${hy}px`}}>
        <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
          {dots.map(([x, y, c], i) => {
            const d = Math.hypot(x - hx, y - hy);
            const a = ease(f, 6 + d / 90, 6 + d / 90 + 8);
            const lit = c && f >= litAt[c] ? ease(f, litAt[c], litAt[c] + 8) : 0;
            const r = 3.4 * a + lit * 1.2;
            return <circle key={i} cx={x} cy={y} r={r} fill={lit > 0 ? `rgba(247,${Math.round(203 + 20 * lit)},${Math.round(21 + 40 * lit)},${0.35 + 0.65 * lit})` : 'rgba(156,200,255,0.26)'} />;
          })}
          {PINS.filter((p) => p.k !== 'india').map((p) => {
            const [x, y] = pins[p.k];
            const mx = (x + hx) / 2, my = Math.min(y, hy) - 120;
            const path = `M ${hx} ${hy} Q ${mx} ${my} ${x} ${y}`;
            const t = ease(f, p.at - 6, p.at + 8);
            return <path key={p.k} d={path} fill="none" stroke={C.orangeLight} strokeWidth={4} strokeDasharray="1000" strokeDashoffset={1000 * (1 - t)}
              style={{filter: 'drop-shadow(0 0 6px rgba(247,203,21,0.9))'}} strokeLinecap="round" opacity={0.9} />;
          })}
        </svg>
        {PINS.map((p) => {
          const [x, y] = pins[p.k];
          const s = useSpring(f, p.at, 9);
          const pulse = ((f - p.at) % 30) / 30;
          return (
            <React.Fragment key={p.k}>
              <div style={{position: 'absolute', left: x - 30, top: y - 30, width: 60, height: 60, borderRadius: 30, border: `3px solid ${C.orangeLight}`,
                transform: `scale(${0.3 + pulse * 1.4})`, opacity: f > p.at ? 1 - pulse : 0}} />
              <div style={{position: 'absolute', left: x - 13, top: y - 13 - (1 - s) * 80, width: 26, height: 26, borderRadius: 13, background: C.white,
                border: `6px solid ${C.orange}`, boxShadow: '0 0 22px rgba(247,203,21,0.9)', opacity: Math.min(1, s * 3)}} />
              <div style={{position: 'absolute', top: y - 26, ...(p.side === 'l' ? {right: W - x + 28} : {left: x + 28}), padding: '8px 18px', borderRadius: 26,
                background: 'rgba(255,255,255,0.96)', color: C.navy, fontFamily: DISPLAY, fontWeight: 700, fontSize: 30, whiteSpace: 'nowrap',
                transform: `scale(${s})`, transformOrigin: p.side === 'l' ? 'right center' : 'left center', boxShadow: '0 8px 24px rgba(0,0,0,0.35)'}}>{p.name}</div>
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      <div style={{position: 'absolute', left: 70, bottom: 150, display: 'flex', alignItems: 'flex-end', gap: 26, transform: `translateY(${(1 - num) * 120}px)`, opacity: Math.min(1, num * 2)}}>
        <Extruded text={String(Math.max(1, n))} size={300} face={['#FFFFFF', '#DCEBFF']} side={[C.blueSide, C.blueDeep]} />
        <Label size={34} style={{paddingBottom: 34, lineHeight: 1.25}}>Countries<br /><span style={{color: C.cyan}}>one standard</span></Label>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 6. Sites: 7 cards
const CARDS: {src: string; x: number; y: number; r: number; from: [number, number]}[] = [
  {src: 'img/m_stadium.jpg', x: 40, y: 120, r: -7, from: [-900, -300]},
  {src: 'img/m_airport.jpg', x: 690, y: 90, r: 6, from: [900, -400]},
  {src: 'img/red.jpg', x: 380, y: 60, r: -2, from: [0, -1100]},
  {src: 'img/m_dc.jpg', x: 20, y: 760, r: 5, from: [-1000, 300]},
  {src: 'img/m_mall.jpg', x: 700, y: 780, r: -6, from: [1000, 500]},
  {src: 'img/m_night.jpg', x: 360, y: 860, r: 3, from: [0, 1100]},
  {src: 'img/m_airport2.jpg', x: 760, y: 430, r: 8, from: [1100, 0]},
];
const Sites: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.min(7, Math.max(0, Math.floor((f - 4) / 5) + 1));
  const big = useSpring(f, 40, 10);
  const drift = interpolate(f, [0, 110], [0, -30], clamp);
  const tick = (f * 4) % 1400;
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 50%, ${C.navy2} 0%, #061226 75%)`}}>
      <BlueprintGrid opacity={0.35} />
      <AbsoluteFill style={{transform: `translateY(${drift}px)`}}>
        {CARDS.map((c, i) => {
          const s = useSpring(f, 4 + i * 5, 14, 0.9);
          const cw = 320, ch = 400;
          return (
            <div key={i} style={{position: 'absolute', left: c.x, top: c.y, width: cw, height: ch, background: '#fff', padding: 10,
              boxShadow: '0 24px 50px rgba(0,0,0,0.55)', transform: `translate(${(1 - s) * c.from[0]}px, ${(1 - s) * c.from[1]}px) rotate(${c.r + (1 - s) * c.r * 4}deg)`,
              opacity: s > 0.01 ? 1 : 0}}>
              <Img src={staticFile(c.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
            </div>
          );
        })}
      </AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at 50% 46%, rgba(6,18,38,${0.75 * big}) 0%, rgba(6,18,38,${0.35 * big}) 40%, transparent 70%)`}} />
      <div style={{position: 'absolute', top: 330, width: '100%', display: 'flex', justifyContent: 'center', transform: `scale(${0.6 + 0.4 * big})`, opacity: Math.min(1, big * 2)}}>
        <Extruded text={String(n)} size={480} face={[C.orangeLight, C.orange]} side={['#C9A100', C.orangeDeep]} />
      </div>
      <div style={{position: 'absolute', top: 800, width: '100%', textAlign: 'center', opacity: ease(f, 48, 60)}}><Pill><Label size={34}>Project sites</Label></Pill></div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 70, height: 64, background: C.orange, overflow: 'hidden', borderTop: '10px solid transparent', borderBottom: '10px solid transparent', borderImage: `${HAZARD} 10`, opacity: ease(f, 30, 40)}}>
        <div style={{position: 'absolute', top: 2, left: -tick, whiteSpace: 'nowrap', fontFamily: DISPLAY, fontWeight: 900, fontSize: 36, color: C.ink, letterSpacing: '0.04em'}}>
          {'STADIUMS  •  AIRPORTS  •  DATA CENTRES  •  MALLS  •  LANDMARKS  •  '.repeat(4)}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 7. Safety: 200 accident-free days
const Safety: React.FC = () => {
  const f = useCurrentFrame();
  const s = useSpring(f, 6, 11);
  const shield = ease(f, 26, 50);
  const check = ease(f, 46, 58);
  const push = interpolate(f, [0, 100], [1.0, 1.06], clamp);
  const n = Math.round(ease(f, 6, 40, 0, 200, (t) => 1 - Math.pow(1 - t, 3)));
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${push})`}}><Photo src="img/safe.jpg" pos="50% 35%" /></AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(10,30,60,0.35) 0%, transparent 40%, rgba(10,20,40,0.65) 100%)'}} />
      <div style={{position: 'absolute', top: 150, width: '100%', display: 'flex', justifyContent: 'center', transform: `translateY(${(1 - s) * 200}px)`, opacity: Math.min(1, s * 2)}}>
        <Extruded text={String(n)} size={340} face={[C.orangeLight, C.orange]} side={['#C9A100', C.orangeDeep]} />
      </div>
      <AbsoluteFill style={{transform: `scale(${push})`}}><Photo src="img/safe_cut.png" pos="50% 35%" /></AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 170, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22}}>
        <svg width={92} height={108} viewBox="0 0 92 108">
          <path d="M46 4 L86 18 L86 52 C86 78 68 96 46 104 C24 96 6 78 6 52 L6 18 Z" fill={`rgba(247,203,21,${0.95 * check})`} stroke="#fff" strokeWidth={6}
            strokeDasharray="320" strokeDashoffset={320 * (1 - shield)} strokeLinejoin="round" />
          <path d="M28 54 L42 68 L66 40" fill="none" stroke={C.ink} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="60" strokeDashoffset={60 * (1 - check)} />
        </svg>
        <div style={{padding: '14px 30px', borderRadius: 40, background: 'rgba(10,20,36,0.82)', opacity: ease(f, 30, 44), transform: `translateX(${(1 - ease(f, 30, 48)) * -30}px)`}}>
          <Label size={34}>Accident-free days</Label>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 8. Team: animated Suraj
const Person: React.FC<{f: number}> = ({f}) => {
  const legs = useSpring(f, 2, 12), body = useSpring(f, 8, 12), head = useSpring(f, 14, 12), hat = useSpring(f, 24, 8, 1);
  const wave = f > 34 ? Math.sin((f - 34) / 4.2) * 22 : 0;
  const armUp = useSpring(f, 30, 10);
  const blink = (f % 50) > 46 ? 0.15 : 1;
  return (
    <svg width={460} height={760} viewBox="0 0 460 760" style={{overflow: 'visible'}}>
      <ellipse cx={230} cy={735} rx={150} ry={20} fill="rgba(11,36,70,0.18)" />
      <g transform={`translate(0 ${(1 - legs) * 300})`} opacity={Math.min(1, legs * 2)}>
        <rect x={168} y={470} width={56} height={250} rx={22} fill="#1E3557" />
        <rect x={236} y={470} width={56} height={250} rx={22} fill="#1E3557" />
        <rect x={150} y={700} width={82} height={34} rx={14} fill="#3A2A1E" />
        <rect x={228} y={700} width={82} height={34} rx={14} fill="#3A2A1E" />
      </g>
      <g transform={`translate(0 ${(1 - body) * 260})`} opacity={Math.min(1, body * 2)}>
        {/* left arm (down) */}
        <rect x={112} y={300} width={50} height={200} rx={24} fill="#1F55D0" transform="rotate(8 137 300)" />
        <circle cx={128} cy={505} r={26} fill="#C98A5E" />
        {/* torso: hi-vis jacket with reflective bands */}
        <rect x={140} y={270} width={180} height={240} rx={40} fill="#1F55D0" />
        <rect x={140} y={380} width={180} height={18} fill="#F7CB15" />
        <rect x={140} y={430} width={180} height={18} fill="#F7CB15" />
        <rect x={222} y={280} width={16} height={230} fill="#0B2A78" opacity={0.6} />
        <rect x={250} y={300} width={48} height={34} rx={6} fill="#F7CB15" />
        <text x={274} y={324} textAnchor="middle" fontFamily={MONO} fontWeight={700} fontSize={16} fill="#0A1C44">AI</text>
        {/* right arm (waving) */}
        <g transform={`rotate(${-150 * armUp + wave} 300 300)`}>
          <rect x={276} y={300} width={50} height={190} rx={24} fill="#1F55D0" />
          <circle cx={301} cy={492} r={26} fill="#C98A5E" />
        </g>
      </g>
      <g transform={`translate(0 ${(1 - head) * -260})`} opacity={Math.min(1, head * 2)}>
        <rect x={208} y={232} width={44} height={44} rx={10} fill="#B97C52" />
        <circle cx={230} cy={190} r={72} fill="#C98A5E" />
        <path d="M168 196 C170 236 196 262 230 262 C264 262 290 236 292 196 C280 228 262 236 230 238 C198 236 180 228 168 196 Z" fill="#2A1E16" />
        <ellipse cx={204} cy={190} rx={8} ry={10 * blink} fill="#1A120C" />
        <ellipse cx={256} cy={190} rx={8} ry={10 * blink} fill="#1A120C" />
        <path d="M208 222 Q230 238 252 222" stroke="#6B3A22" strokeWidth={6} fill="none" strokeLinecap="round" />
      </g>
      <g transform={`translate(0 ${(1 - hat) * -420})`} opacity={hat > 0.01 ? 1 : 0}>
        <path d="M150 168 C150 98 190 76 230 76 C270 76 310 98 310 168 Z" fill={C.orange} />
        <rect x={136} y={160} width={188} height={22} rx={11} fill={C.orangeDeep} />
        <rect x={222} y={78} width={16} height={84} rx={6} fill="#FFE066" />
      </g>
    </svg>
  );
};
const Team: React.FC = () => {
  const f = useCurrentFrame();
  const ring = ease(f, 20, 70);
  const yrs = Math.max(1, Math.min(5, Math.ceil(ring * 5)));
  const R = 150, circ = 2 * Math.PI * R;
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg, #F6F1E7 0%, #EADFCB 100%)'}}>
      <div style={{position: 'absolute', inset: 0, opacity: 0.6, backgroundImage: 'linear-gradient(rgba(11,36,70,0.07) 2px, transparent 2px), linear-gradient(90deg, rgba(11,36,70,0.07) 2px, transparent 2px)', backgroundSize: '90px 90px'}} />
      <div style={{position: 'absolute', left: -10, top: 300}}><Person f={f} /></div>
      <div style={{position: 'absolute', right: 70, top: 310, width: 2 * R + 40, height: 2 * R + 40}}>
        <svg width={2 * R + 40} height={2 * R + 40} style={{position: 'absolute', inset: 0, transform: 'rotate(-90deg)'}}>
          <circle cx={R + 20} cy={R + 20} r={R} stroke="rgba(11,36,70,0.12)" strokeWidth={22} fill="none" />
          <circle cx={R + 20} cy={R + 20} r={R} stroke={C.blue} strokeWidth={22} fill="none" strokeLinecap="round" strokeDasharray={circ} strokeDashoffset={circ * (1 - ring)} />
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', opacity: ease(f, 18, 28)}}>
          <Extruded text={`${yrs}+`} size={150} face={[C.blueLight, C.blue]} side={[C.blueSide, C.blueDeep]} depth={10} />
          <Label size={26} color={C.navy} style={{marginTop: 14}}>Years</Label>
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 130, textAlign: 'center', opacity: ease(f, 6, 18)}}>
        <Label size={28} color={C.blue}>The people behind the platform</Label>
      </div>
      <div style={{position: 'absolute', right: 70, top: 720, width: 420, textAlign: 'center', opacity: ease(f, 40, 54), transform: `translateY(${(1 - ease(f, 40, 58)) * 30}px)`}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 52, color: C.navy, lineHeight: 1.05}}>Suraj Kumar<br />Pandey</div>
        <Label size={22} color={C.blue} style={{marginTop: 14}}>Head of Operations</Label>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 9. Finale: 5 stars, thank you, wordmark
const Star: React.FC<{size: number; fill: number}> = ({size, fill}) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFE08A" /><stop offset="1" stopColor="#FFAE1A" /></linearGradient></defs>
    <path d="M50 4 L62 36 L96 38 L70 60 L79 94 L50 75 L21 94 L30 60 L4 38 L38 36 Z" fill="rgba(255,255,255,0.15)" stroke="rgba(255,255,255,0.5)" strokeWidth={2} />
    <path d="M50 4 L62 36 L96 38 L70 60 L79 94 L50 75 L21 94 L30 60 L4 38 L38 36 Z" fill="url(#sg)" style={{transformOrigin: '50px 50px', transform: `scale(${fill})`}} />
  </svg>
);
const Finale: React.FC = () => {
  const f = useCurrentFrame();
  const starsOut = ease(f, 44, 58);
  const ty = useSpring(f, 50, 12);
  const brand = ease(f, 66, 82);
  const push = interpolate(f, [0, 120], [1.12, 1.0], clamp);
  return (
    <AbsoluteFill style={{backgroundColor: '#06101F'}}>
      <AbsoluteFill style={{transform: `scale(${push})`}}>
        <Photo src="img/night.jpg" pos="50% 30%" style={{filter: 'brightness(0.45) saturate(0.9) blur(2px)'}} />
      </AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 42%, rgba(31,85,208,0.45) 0%, transparent 60%), linear-gradient(180deg, rgba(6,16,31,0.2), rgba(6,16,31,0.8))'}} />
      <div style={{position: 'absolute', top: 360, width: '100%', display: 'flex', justifyContent: 'center', gap: 14, opacity: 1 - starsOut, transform: `translateY(${-starsOut * 120}px) scale(${1 - starsOut * 0.3})`}}>
        {[0, 1, 2, 3, 4].map((i) => <Star key={i} size={150} fill={useSpring(f, 4 + i * 5, 9)} />)}
      </div>
      <Label size={30} style={{position: 'absolute', top: 545, width: '100%', textAlign: 'center', opacity: ease(f, 26, 36) * (1 - starsOut)}}>Rated 5 stars by our customers</Label>
      <div style={{position: 'absolute', top: 300, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `translateY(${(1 - ty) * 160}px)`, opacity: Math.min(1, ty * 2)}}>
        <Extruded text="THANK" size={230} face={['#FFFFFF', '#E4EEFF']} side={[C.blueSide, C.blueDeep]} />
        <Extruded text="YOU" size={230} style={{marginTop: 12}} />
      </div>
      <div style={{position: 'absolute', bottom: 130, width: '100%', textAlign: 'center', opacity: brand, transform: `translateY(${(1 - brand) * 30}px)`}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 70, color: '#fff', letterSpacing: '0.08em'}}>
          AERIAL <span style={{color: C.orange}}>INFRA</span>
        </div>
        <div style={{margin: '14px auto 0', width: 360 * brand, height: 12, background: HAZARD}} />
        <Label size={24} color={C.cyan} style={{marginTop: 14}}>Safety & precision · see you higher in 2027</Label>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- persistent HUD: altimeter + mark
const Hud: React.FC = () => {
  const f = useCurrentFrame();
  const vis = ease(f, 10, 24) * (1 - ease(f, SCENES.finale[0] - 6, SCENES.finale[0] + 6));
  const scroll = f * 3.2;
  const ticks = [];
  for (let i = -2; i < 60; i++) {
    const y = ((i * 26 + scroll) % (H + 60)) - 30;
    const big = i % 5 === 0;
    ticks.push(<div key={i} style={{position: 'absolute', right: 0, top: y, width: big ? 30 : 14, height: 2, background: `rgba(255,255,255,${big ? 0.75 : 0.4})`}} />);
  }
  const progress = f / SCENES.finale[0];
  return (
    <AbsoluteFill style={{opacity: vis, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', right: 26, top: 0, bottom: 0, width: 34, mixBlendMode: 'screen'}}>{ticks}</div>
      <div style={{position: 'absolute', right: 66, top: H * (0.86 - 0.72 * Math.min(1, progress)) - 14, fontFamily: MONO, fontWeight: 700, fontSize: 18, color: C.orangeLight,
        display: 'flex', alignItems: 'center', gap: 8, textShadow: '0 1px 8px rgba(0,0,0,0.8)'}}>
        <div style={{width: 0, height: 0, borderTop: '9px solid transparent', borderBottom: '9px solid transparent', borderLeft: `14px solid ${C.orange}`}} />
      </div>
      <div style={{position: 'absolute', left: 44, top: 44, padding: '10px 18px', borderRadius: 24, background: 'rgba(8,18,34,0.7)', fontFamily: MONO, fontWeight: 700, fontSize: 20, letterSpacing: '0.18em', color: '#fff'}}>
        AERIAL INFRA <span style={{color: C.orangeLight}}>/ 2026</span>
      </div>
    </AbsoluteFill>
  );
};

export const AerialInfra: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: C.navy}}>
    <Scene k="open"><Open /></Scene>
    <Scene k="growth"><Growth /></Scene>
    <Scene k="fleet"><Fleet /></Scene>
    <Scene k="hours"><Hours /></Scene>
    <Scene k="map"><MapScene /></Scene>
    <Scene k="sites"><Sites /></Scene>
    <Scene k="safety"><Safety /></Scene>
    <Scene k="team"><Team /></Scene>
    <Scene k="finale"><Finale /></Scene>
    <Hud />
  </AbsoluteFill>
);
