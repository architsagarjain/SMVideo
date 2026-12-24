// The four look frames. Each scene is laid out in its final, settled state.
import React from 'react';
import {Img} from 'remotion';
import {C, Fill, Head, Line, M, Machine, Plate, src} from './kit';

export const Intro: React.FC = () => (
  <Fill style={{backgroundColor: C.navy}}>
    <Plate name="intro.jpg" />
    <Fill style={{background: 'linear-gradient(180deg, rgba(3,14,48,.45) 0%, rgba(3,14,48,0) 45%)'}} />
    <Line size={44} weight={700} style={{position: 'absolute', left: M, top: 92}}>Aerial Infra</Line>
    <Head size={566} style={{position: 'absolute', left: M - 10, top: 190}}>2026</Head>
    <Line size={46} style={{position: 'absolute', left: M, top: 676}}>The year in review</Line>
    <Machine name="05_white_full_reach.png" ar={735 / 1400} h={850} x={812} y={1296} reflect={0} shadow={0.7} grade="brightness(.97) contrast(1.08) sepia(.14) saturate(1.2) drop-shadow(-10px 14px 18px rgba(4,16,50,.38))" />
  </Fill>
);

export const Fleet: React.FC = () => (
  <Fill style={{backgroundColor: C.navy}}>
    <Plate name="fleet_studio.jpg" />
    <Fill style={{background: 'linear-gradient(180deg, rgba(4,18,66,.55) 0%, rgba(4,18,66,.15) 45%, rgba(4,18,66,0) 62%)'}} />
    <Head size={560} style={{position: 'absolute', left: M - 10, top: 128}}>5</Head>
    <div style={{position: 'absolute', left: 350, top: 392}}>
      <Line size={64} weight={700}>machines</Line>
      <Line size={46} color={C.yellow} weight={700} style={{marginTop: 4}}>2 added this year</Line>
    </div>
    <Machine name="10_red_full_reach.png" ar={443 / 1400} h={620} x={962} y={1030} grade="brightness(1.12)" />
    <Machine name="07_yellow_threequarter.png" ar={985 / 1400} h={486} x={200} y={1022} grade="brightness(1.12)" />
    <Machine name="02_white_front.png" ar={1195 / 1400} h={486} x={545} y={1040} grade="brightness(1.22)" />
    <Machine name="11_green_tracked.png" ar={1400 / 487} h={196} x={322} y={1258} />
    <Machine name="01_white_side.png" ar={1023 / 1400} h={440} x={782} y={1270} grade="brightness(1.06)" />
  </Fill>
);

const PIN: Record<string, [number, number]> = {india: [545, 640], nepal: [580, 577], dubai: [319, 615], singapore: [801, 877]};
export const Countries: React.FC = () => {
  const S = 1.5, ox = 238, oy = 100;                         // crop of the 1122x1402 relief plate
  const at = (p: [number, number]) => ({x: (p[0] - ox) * S, y: (p[1] - oy) * S});
  const layer: React.CSSProperties = {position: 'absolute', left: -ox * S, top: -oy * S, width: 1122 * S, height: 1402 * S};
  const label = (t: string, k: string, dx: number, dy: number, dark = false) => {
    const p = at(PIN[k]);
    return <Line key={k} size={k === 'india' ? 54 : 40} weight={700} color={dark ? C.navy : C.white} style={{position: 'absolute', left: p.x + dx, top: p.y + dy, whiteSpace: 'nowrap'}}>{t}</Line>;
  };
  const s = at(PIN.singapore);
  return (
    <Fill style={{backgroundColor: '#021845'}}>
      <Img src={src('map.jpg')} style={layer} />
      {['india', 'nepal', 'uae'].map((c) => <Img key={c} src={src(`map_${c}.png`)} style={layer} />)}
      <Fill style={{background: 'linear-gradient(180deg, #021845 0%, rgba(2,24,69,.96) 27%, rgba(2,24,69,.6) 38%, rgba(2,24,69,0) 48%)'}} />
      <div style={{position: 'absolute', left: s.x - 13, top: s.y - 13, width: 26, height: 26, borderRadius: 13, background: C.yellow, boxShadow: '0 0 0 10px rgba(247,203,21,.28)'}} />
      <Head size={560} style={{position: 'absolute', left: M - 10, top: 128}}>4</Head>
      <Line size={64} weight={700} style={{position: 'absolute', left: 362, top: 454}}>countries</Line>
      {label('India', 'india', -70, 20, true)}
      {label('Nepal', 'nepal', 18, -78, true)}
      {label('Dubai', 'dubai', -86, 50, true)}
      <div style={{position: 'absolute', left: s.x - 1, top: s.y - 98, width: 2, height: 84, background: C.white}} />
      {label('Singapore', 'singapore', 14, -122)}
    </Fill>
  );
};

export const People: React.FC = () => (
  <Fill style={{backgroundColor: C.navy}}>
    <Plate name="people.jpg" />
    <Head size={560} style={{position: 'absolute', left: M - 10, top: 128}}>5+</Head>
    <Line size={64} weight={700} style={{position: 'absolute', left: M, top: 566}}>years</Line>
    <Img src={src('person.png')} style={{position: 'absolute', left: 420, top: 190, width: 640, filter: 'saturate(.8) contrast(1.05) brightness(.97) drop-shadow(0 30px 50px rgba(2,8,28,.55))'}} />
    <Fill style={{background: 'linear-gradient(180deg, rgba(3,11,32,0) 62%, rgba(3,11,32,.92) 88%)'}} />
    <div style={{position: 'absolute', left: M, top: 1118}}>
      <Head size={132} style={{lineHeight: 0.9, wordSpacing: '0.06em'}}>Suraj Kumar Pandey</Head>
      <Line size={42} color={C.yellow} weight={700} style={{marginTop: 8}}>Head of Operations</Line>
    </div>
  </Fill>
);
