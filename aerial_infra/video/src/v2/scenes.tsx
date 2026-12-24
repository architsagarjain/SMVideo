// Scenes of the 30 s film. Local frame 0 = the cut into the scene (scenes mount a few frames earlier for the transition).
import React from 'react';
import {Img} from 'remotion';
import {C, Fill, Head, INOUT, Lift, Line, M, Machine, mv, OUT, Plate, Rise, SOFT, src, useF} from './kit';

const lin = (n: number) => n;
const push = (f: number, len: number, a = 1.07, b = 1) => ({transform: `scale(${mv(f, -9, len + 9, a, b, lin)})`});
const NUM = {position: 'absolute' as const, left: M - 10, top: 128};
const big = 560;

export const Intro: React.FC = () => {
  const f = useF();
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Plate name="intro.jpg" style={{transformOrigin: '20% 80%', ...push(f, 90, 1.12, 1.02)}} />
      <Fill style={{background: 'linear-gradient(180deg, rgba(3,14,48,.45) 0%, rgba(3,14,48,0) 45%)'}} />
      <Rise at={6} style={{left: M, top: 92}}><Line size={48} weight={700}>Aerial Infra</Line></Rise>
      {['2', '0', '2', '6'].map((c, i) => <Rise key={i} at={2 + i * 3} dur={26} style={{left: M - 10 + i * 230, top: 190}}><Head size={566}>{c}</Head></Rise>)}
      <Rise at={30} style={{left: M, top: 676}}><Line size={46}>The year in review</Line></Rise>
      <Lift name="05_white_full_reach.png" h={850} x={812} y={1296} ext={mv(f, 4, 74, -390, 0, SOFT)} shadow={0.7}
        grade="brightness(.97) contrast(1.08) sepia(.14) saturate(1.2) drop-shadow(-10px 14px 18px rgba(4,16,50,.38))" />
    </Fill>
  );
};

export const Growth: React.FC = () => {
  const f = useF();
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Plate name="growth.jpg" style={{transformOrigin: '50% 0%', ...push(f, 75, 1, 1.07)}} />
      <Fill style={{background: 'linear-gradient(180deg, rgba(3,20,70,0) 20%, rgba(3,20,70,.28) 45%, rgba(3,20,70,0) 75%)'}} />
      <Rise at={0} style={{left: M - 10, top: 420}}><Head size={510} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(mv(f, 2, 34, 0, 8, SOFT))}%</Head></Rise>
      <Rise at={10} style={{left: M, top: 822}}><Line size={64} weight={700}>growth</Line></Rise>
      <Lift name="06_white_boom_up.png" h={1010} x={836} y={1512} ext={mv(f, 0, 62, -290, 0, SOFT)} shadow={0}
        grade="brightness(.98) contrast(1.06) sepia(.1) saturate(1.15) drop-shadow(-8px 12px 16px rgba(4,16,50,.3))" />
    </Fill>
  );
};

const FLEET: {n: string; ar: number; h: number; x: number; y: number; g?: string; at: number; from: number}[] = [
  {n: '10_red_full_reach.png', ar: 443 / 1400, h: 620, x: 962, y: 1030, g: 'brightness(1.12)', at: 15, from: 420},
  {n: '07_yellow_threequarter.png', ar: 985 / 1400, h: 486, x: 200, y: 1022, g: 'brightness(1.12)', at: 0, from: -620},
  {n: '02_white_front.png', ar: 1195 / 1400, h: 486, x: 545, y: 1040, g: 'brightness(1.22)', at: 8, from: 820},
  {n: '11_green_tracked.png', ar: 1400 / 487, h: 196, x: 322, y: 1258, at: 45, from: -720},
  {n: '01_white_side.png', ar: 1023 / 1400, h: 440, x: 782, y: 1270, g: 'brightness(1.06)', at: 53, from: 560},
];
export const Fleet: React.FC = () => {
  const f = useF();
  const count = Math.max(1, FLEET.filter((m) => f >= m.at + 1).length);
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Fill style={{transformOrigin: '50% 75%', ...push(f, 105, 1.05, 1)}}>
        <Plate name="fleet_studio.jpg" />
        <Fill style={{background: 'linear-gradient(180deg, rgba(4,18,66,.55) 0%, rgba(4,18,66,.15) 45%, rgba(4,18,66,0) 62%)'}} />
        {FLEET.map((m) => <Machine key={m.n} name={m.n} ar={m.ar} h={m.h} x={m.x + mv(f, m.at - 6, m.at + 26, m.from, 0)} y={m.y} grade={m.g} />)}
      </Fill>
      <Rise at={-2} style={NUM}><Head size={big}>{count}</Head></Rise>
      <Rise at={8} style={{left: 350, top: 392}}><Line size={64} weight={700}>machines</Line></Rise>
      <Rise at={44} style={{left: 350, top: 470}}><Line size={46} weight={700} color={C.yellow}>2 added this year</Line></Rise>
    </Fill>
  );
};

export const Hours: React.FC = () => {
  const f = useF();
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Plate name="hours.jpg" style={{transformOrigin: '50% 90%', ...push(f, 75, 1.09, 1.01)}} />
      <Fill style={{background: 'linear-gradient(180deg, rgba(3,12,44,.35) 0%, rgba(3,12,44,0) 50%)'}} />
      <Lift name="08_yellow_front.png" h={1010} x={730} y={1452} ext={mv(f, 0, 60, -260, 0, SOFT)} shadow={0.5}
        grade="brightness(.86) contrast(1.1) saturate(1.05) drop-shadow(-8px 12px 20px rgba(2,8,28,.5))" />
      <Rise at={-2} style={NUM}><Head size={362} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(mv(f, 0, 44, 0, 2500, OUT)).toLocaleString('en-IN')}+</Head></Rise>
      <Rise at={8} style={{left: M, top: 440}}><Line size={64} weight={700}>hours on site</Line></Rise>
    </Fill>
  );
};

const PIN: Record<string, [number, number]> = {india: [545, 640], nepal: [580, 577], dubai: [319, 615], singapore: [801, 877]};
const ON = {india: 8, nepal: 23, dubai: 38, singapore: 53};
export const Countries: React.FC = () => {
  const f = useF();
  const S = 1.5, ox = 238, oy = 100, at = (p: [number, number]) => ({x: (p[0] - ox) * S, y: (p[1] - oy) * S});
  const layer: React.CSSProperties = {position: 'absolute', left: -ox * S, top: -oy * S, width: 1122 * S, height: 1402 * S};
  const fill = (img: string, key: keyof typeof ON, r: number) => {
    const p = PIN[key === 'india' ? 'india' : key];
    return <Img key={img} src={src(`map_${img}.png`)} style={{...layer, clipPath: `circle(${mv(f, ON[key], ON[key] + 26, 0, r * S, SOFT)}px at ${p[0] * S}px ${p[1] * S}px)`}} />;
  };
  const label = (t: string, k: keyof typeof ON, dx: number, dy: number, dark = true) => {
    const p = at(PIN[k]);
    return <Rise key={k} at={ON[k] + 8} dur={20} style={{left: p.x + dx, top: p.y + dy, whiteSpace: 'nowrap'}}><Line size={k === 'india' ? 74 : k === 'singapore' ? 52 : 58} weight={700} color={dark ? C.navy : C.white}>{t}</Line></Rise>;
  };
  const s = at(PIN.singapore), iw = at([480, 690]), ie = at([556, 748]), d = at(PIN.dubai), sg = mv(f, ON.singapore, ON.singapore + 14, 0, 1);
  const ring = ((f - ON.singapore) % 40) / 40;
  const arc = (a: {x: number; y: number}, b: {x: number; y: number}, up: number, start: number) => (
    <path d={`M${a.x},${a.y} Q${(a.x + b.x) / 2},${Math.min(a.y, b.y) - up} ${b.x},${b.y}`} pathLength={1} strokeDasharray={1} strokeDashoffset={mv(f, start, start + 18, 1, 0, INOUT)} opacity={f >= start ? 1 : 0} />
  );
  const count = Math.max(1, Object.values(ON).filter((v) => f >= v + 4).length);
  return (
    <Fill style={{backgroundColor: '#021845', overflow: 'hidden', perspective: 1500}}>
      <Fill style={{transformOrigin: '50% 62%', transform: `rotateX(${mv(f, -9, 70, 34, 0, OUT)}deg) scale(${mv(f, -9, 114, 1.22, 1, OUT)})`}}>
        <Img src={src('map.jpg')} style={layer} />
        {fill('india', 'india', 300)}{fill('nepal', 'nepal', 60)}{fill('uae', 'dubai', 60)}
        <svg width={1080} height={1350} style={{position: 'absolute', inset: 0, overflow: 'visible'}} fill="none" stroke={C.white} strokeWidth={4} strokeLinecap="round">
          {arc(iw, d, 70, ON.dubai - 12)}{arc(ie, s, 50, ON.singapore - 14)}
        </svg>
        {sg > 0 && <>
          <div style={{position: 'absolute', left: s.x - 13, top: s.y - 13, width: 26, height: 26, borderRadius: 13, background: C.yellow, transform: `scale(${sg})`}} />
          <div style={{position: 'absolute', left: s.x - 13, top: s.y - 13, width: 26, height: 26, borderRadius: 13, border: `3px solid ${C.yellow}`, transform: `scale(${1 + ring * 2.2})`, opacity: 1 - ring}} />
        </>}
        {label('India', 'india', -100, -44)}{label('Nepal', 'nepal', 18, -78)}{label('Dubai', 'dubai', 54, 78, false)}{label('Singapore', 'singapore', -18, -122, false)}
      </Fill>
      <Fill style={{background: 'linear-gradient(180deg, #021845 0%, rgba(2,24,69,.96) 27%, rgba(2,24,69,.6) 38%, rgba(2,24,69,0) 48%)'}} />
      <Rise at={-2} style={NUM}><Head size={big}>{count}</Head></Rise>
      <Rise at={8} style={{left: 352, top: 398}}><Head size={156} style={{lineHeight: 0.95, letterSpacing: 0}}>{count === 1 ? 'country' : 'countries'}</Head></Rise>
    </Fill>
  );
};

const G = 20, R1 = (912 - 2 * G) / 3, R2 = (912 - 3 * G) / 4, TH = 262, Y0 = 590;
const TILES = [
  {n: 'p2', x: M, y: Y0, w: R1, pos: '50% 20%'}, {n: 'p1', x: M + R1 + G, y: Y0, w: R1, pos: '50% 38%'}, {n: 'p3', x: M + 2 * (R1 + G), y: Y0, w: R1, pos: '50% 45%'},
  {n: 'p4', x: M, y: Y0 + TH + G, w: R2, pos: '30% 75%'}, {n: 'p5', x: M + R2 + G, y: Y0 + TH + G, w: R2, pos: '50% 55%'},
  {n: 'p6', x: M + 2 * (R2 + G), y: Y0 + TH + G, w: R2, pos: '50% 65%'}, {n: 'p7', x: M + 3 * (R2 + G), y: Y0 + TH + G, w: R2, pos: '45% 55%'},
];
export const Projects: React.FC = () => {
  const f = useF();
  const cy = Y0 + TH / 2, p = mv(f, 8, 56, 0, 1, INOUT), s = Math.exp(Math.log(5.25) * (1 - p)) * mv(f, 56, 114, 1, 1.025, lin);
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Fill style={{transformOrigin: `540px ${cy}px`, transform: `translateY(${(675 - cy) * (1 - p)}px) scale(${s})`}}>
        <Plate name="projects_wall.jpg" />
        {TILES.map((t) => (
          <div key={t.n} style={{position: 'absolute', left: t.x, top: t.y, width: t.w, height: TH, overflow: 'hidden', boxShadow: '0 16px 30px rgba(0,5,22,.6), 0 0 0 5px #fff'}}>
            <Img src={src(`${t.n}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: t.pos}} />
          </div>
        ))}
      </Fill>
      <Rise at={47} style={NUM}><Head size={big}>7</Head></Rise>
      <Rise at={55} style={{left: 344, top: 398}}><Head size={156} style={{lineHeight: 0.95, letterSpacing: 0}}>project sites</Head></Rise>
    </Fill>
  );
};

export const Safety: React.FC = () => {
  const f = useF();
  const ry = mv(f, -4, 46, -82, 0) + mv(f, 40, 84, 0, 7, SOFT), w = 520, h = w * 727 / 652, top = 648;
  const shine = mv(f, 26, 62, -60, 160, SOFT);
  const mask = {WebkitMaskImage: `url(${src('shield_cut.png')})`, maskImage: `url(${src('shield_cut.png')})`, WebkitMaskSize: '100% 100%', maskSize: '100% 100%'};
  const shield = (
    <div style={{position: 'relative', width: w, height: h, transform: `rotateY(${ry}deg)`}}>
      <Img src={src('shield_cut.png')} style={{width: w, height: h}} />
      <div style={{position: 'absolute', inset: 0, ...mask, background: `linear-gradient(105deg, transparent ${shine - 18}%, rgba(255,255,255,.55) ${shine}%, transparent ${shine + 18}%)`}} />
    </div>
  );
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Plate name="people.jpg" style={{transformOrigin: '50% 60%', transform: `translateY(210px) scale(${mv(f, -9, 84, 1.32, 1.24, lin)})`}} />
      <div style={{position: 'absolute', left: 540 - w / 2, top, perspective: 1400}}>{shield}</div>
      <div style={{position: 'absolute', left: 540 - w / 2, top: top + h + 14, perspective: 1400, opacity: 0.28, filter: 'blur(5px)', height: 1350 - top - h - 14, overflow: 'hidden', WebkitMaskImage: 'linear-gradient(180deg,#000,transparent 85%)'}}>
        <div style={{transform: 'scaleY(-1)'}}>{shield}</div>
      </div>
      <Rise at={-2} style={NUM}><Head size={big} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(mv(f, 0, 40, 0, 200, OUT))}</Head></Rise>
      <Rise at={8} style={{left: M, top: 566}}><Line size={56} weight={700}>accident-free days</Line></Rise>
    </Fill>
  );
};

export const People: React.FC = () => {
  const f = useF();
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Plate name="people.jpg" style={{transformOrigin: '65% 40%', transform: `scale(${mv(f, -9, 99, 1.18, 1.06, lin)}) translateX(4%)`, filter: `brightness(${mv(f, 0, 30, 0.6, 1, SOFT)})`}} />
      <Rise at={4} style={NUM}><Head size={big}>5+</Head></Rise>
      <Rise at={12} style={{left: M, top: 566}}><Line size={64} weight={700}>years</Line></Rise>
      <div style={{position: 'absolute', left: 420, top: 190, width: 640, transformOrigin: '50% 100%', transform: `translateY(${mv(f, -6, 34, 130, 0)}px) scale(${mv(f, 0, 99, 1, 1.03, lin)})`}}>
        <Img src={src('person.png')} style={{width: 640, display: 'block', filter: 'saturate(.8) contrast(1.05) brightness(.97) drop-shadow(0 30px 50px rgba(2,8,28,.55))'}} />
      </div>
      <Fill style={{background: 'linear-gradient(180deg, rgba(3,11,32,0) 62%, rgba(3,11,32,.92) 88%)'}} />
      <Rise at={18} style={{left: M, top: 1118, whiteSpace: 'nowrap'}}><Head size={132} style={{lineHeight: 0.98, wordSpacing: '0.06em'}}>Suraj Kumar Pandey</Head></Rise>
      <Rise at={28} style={{left: M, top: 1252}}><Line size={42} color={C.yellow} weight={700}>Head of Operations</Line></Rise>
    </Fill>
  );
};

export const Stars: React.FC = () => {
  const f = useF();
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Plate name="texture_dark.jpg" style={{...push(f, 60, 1.16, 1.04)}} />
      <Fill style={{background: 'rgba(3,12,40,.3)'}} />
      {[0, 1, 2, 3, 4].map((i) => {
        const a = 2 + i * 4, p = mv(f, a, a + 16, 0, 1);
        return <Img key={i} src={src(`star${i}.png`)} style={{position: 'absolute', left: M + i * 186, top: 420, width: 168, opacity: mv(f, a, a + 5, 0, 1), transform: `perspective(700px) rotateY(${(1 - p) * -80}deg) scale(${0.7 + 0.3 * p})`, filter: 'drop-shadow(0 14px 18px rgba(0,5,25,.45))'}} />;
      })}
      <Rise at={14} style={{left: M - 4, top: 668, whiteSpace: 'nowrap'}}><Head size={232} style={{lineHeight: 0.9}}>5-star rated</Head></Rise>
      <Rise at={22} style={{left: M, top: 896}}><Line size={56} weight={700}>on Justdial</Line></Rise>
    </Fill>
  );
};

export const End: React.FC = () => {
  const f = useF();
  return (
    <Fill style={{backgroundColor: C.navy, overflow: 'hidden'}}>
      <Plate name="thankyou.jpg" style={{transformOrigin: '50% 100%', transform: `scale(${mv(f, -9, 120, 1.1, 1, SOFT)})`}} />
      <Rise at={4} dur={28} style={{left: M - 4, top: 250, whiteSpace: 'nowrap'}}><Head size={280} style={{lineHeight: 0.95}}>Thank you</Head></Rise>
      <Rise at={16} style={{left: M, top: 532}}><Line size={56} weight={500}>See you higher in 2027</Line></Rise>
      <Rise at={36} style={{left: M, top: 92}}><Line size={48} weight={700}>Aerial Infra</Line></Rise>
      <Lift name="05_white_full_reach.png" h={640} x={300} y={1336} ext={mv(f, 0, 80, -390, 0, SOFT)} shadow={0.6} grade="brightness(.62) contrast(1.12) saturate(1.1)" />
    </Fill>
  );
};
