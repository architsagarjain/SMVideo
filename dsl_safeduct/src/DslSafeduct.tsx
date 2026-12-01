import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import layout from '../public/assets/layout.json';

const MAROON = '#5a0b0d';
const XFADE = 12; // frames of crossfade between shots
const END_CARD = 80; // frames for the closing logo card

// shots prepared by tools/prep_clips.sh (frame counts at 30 fps) and their optional labels
const SHOTS: {file: string; frames: number; label?: string}[] = [
  {file: 'shot_a', frames: 121, label: 'Outdoor gantry crane site'},
  {file: 'shot_b', frames: 121, label: 'DSL SAFEDUCT along the runway'},
  {file: 'shot_c', frames: 135},
  {file: 'shot_d', frames: 151, label: 'Current collector on the Safeduct'},
  {file: 'shot_e', frames: 136},
  {file: 'shot_f', frames: 120, label: 'Enclosed conductor system'},
  {file: 'shot_g', frames: 121},
];

const starts: number[] = [];
SHOTS.reduce((t, s, i) => {
  starts.push(t);
  return t + s.frames - (i < SHOTS.length - 1 ? XFADE : 0);
}, 0);
const lastShotEnd = starts[starts.length - 1] + SHOTS[SHOTS.length - 1].frames;
const END_START = lastShotEnd - 30;
export const TOTAL_FRAMES = END_START + END_CARD;

const ease = Easing.bezier(0.22, 1, 0.36, 1);
const ramp = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});

type Box = {x: number; y: number; w: number; h: number};

const Layer: React.FC<{name: string; box: Box; style?: React.CSSProperties}> = ({name, box, style}) => (
  <Img
    src={staticFile(`assets/${name}.png`)}
    style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, ...style}}
  />
);

// a line of lettering that rises out of a mask
const RiseLine: React.FC<{name: string; box: Box; at: number; dist?: number}> = ({name, box, at, dist = 1}) => {
  const f = useCurrentFrame();
  const p = ramp(f, at, at + 18);
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h + 4, overflow: 'hidden'}}>
      <Img
        src={staticFile(`assets/${name}.png`)}
        style={{width: box.w, height: box.h, transform: `translateY(${(1 - p) * box.h * dist}px)`, opacity: p}}
      />
    </div>
  );
};

const FadeLine: React.FC<{name: string; box: Box; at: number}> = ({name, box, at}) => {
  const f = useCurrentFrame();
  const p = ramp(f, at, at + 16);
  return <Layer name={name} box={box} style={{opacity: p, transform: `translateY(${(1 - p) * 10}px)`}} />;
};

const Label: React.FC<{text: string; frames: number}> = ({text, frames}) => {
  const f = useCurrentFrame();
  const inP = ramp(f, 14, 30);
  const outP = ramp(f, frames - 26, frames - 12);
  const p = inP * (1 - outP);
  return (
    <div
      style={{
        position: 'absolute',
        left: 26,
        bottom: 30,
        display: 'flex',
        alignItems: 'center',
        gap: 12,
        padding: '10px 20px 10px 16px',
        background: 'rgba(90,11,13,0.92)',
        borderRadius: 8,
        color: 'white',
        fontFamily: 'Poppins',
        fontWeight: 500,
        fontSize: 24,
        letterSpacing: 0.3,
        opacity: p,
        transform: `translateX(${(1 - inP) * -24}px)`,
        boxShadow: '0 6px 18px rgba(0,0,0,0.25)',
      }}
    >
      <div style={{width: 4, height: 24, background: '#f2a33a', borderRadius: 2}} />
      {text}
    </div>
  );
};

const Shot: React.FC<{file: string; frames: number; first: boolean; label?: string}> = ({file, frames, first, label}) => {
  const f = useCurrentFrame();
  const opacity = first ? 1 : ramp(f, 0, XFADE);
  // slow push-in keeps handheld footage feeling deliberate
  const scale = interpolate(f, [0, frames], [1.0, 1.045]);
  return (
    <AbsoluteFill style={{opacity}}>
      <OffthreadVideo
        src={staticFile(`clips/${file}.mp4`)}
        muted
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})`}}
      />
      {label ? <Label text={label} frames={frames} /> : null}
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const bg = ramp(f, 0, 18);
  const logo = ramp(f, 10, 34);
  const url = ramp(f, 22, 42);
  const L = layout.logo;
  const w = 560;
  const h = (L.h / L.w) * w;
  return (
    <AbsoluteFill style={{background: `rgba(246,246,246,${bg})`, alignItems: 'center', justifyContent: 'center'}}>
      <Img
        src={staticFile('assets/logo.png')}
        style={{width: w, height: h, opacity: logo, transform: `scale(${0.94 + 0.06 * logo})`}}
      />
      <div
        style={{
          marginTop: 30,
          fontFamily: 'Poppins',
          fontWeight: 600,
          fontSize: 30,
          color: MAROON,
          letterSpacing: 1,
          opacity: url,
          transform: `translateY(${(1 - url) * 12}px)`,
        }}
      >
        www.speedocontrols.com
      </div>
    </AbsoluteFill>
  );
};

const useFonts = () => {
  const [handle] = React.useState(() => delayRender('fonts'));
  React.useEffect(() => {
    const faces = [
      new FontFace('Poppins', `url(${staticFile('fonts/poppins-latin-500-normal.woff2')})`, {weight: '500'}),
      new FontFace('Poppins', `url(${staticFile('fonts/poppins-latin-600-normal.woff2')})`, {weight: '600'}),
    ];
    Promise.all(faces.map((ff) => ff.load()))
      .then((loaded) => {
        loaded.forEach((ff) => document.fonts.add(ff));
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);
};

export const DslSafeduct: React.FC = () => {
  useFonts();
  const f = useCurrentFrame();
  const F = layout.frame;
  const frameIn = ramp(f, 4, 26);
  const logoIn = ramp(f, 0, 20);
  const footerIn = ramp(f, 8, 30);
  const progress = interpolate(f, [0, END_START], [0, 1], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{background: '#f4f4f4'}}>
      <Img src={staticFile('assets/plate.png')} style={{position: 'absolute', width: 1080, height: 1080}} />

      {/* header logo */}
      <Layer name="logo" box={layout.logo} style={{opacity: logoIn, transform: `translateY(${(1 - logoIn) * -14}px)`}} />

      {/* video frame */}
      <div
        style={{
          position: 'absolute',
          left: F.x,
          top: F.y,
          width: F.w,
          height: F.h,
          borderRadius: F.radius,
          border: `${F.border}px solid #111`,
          overflow: 'hidden',
          background: '#1a1a1a',
          opacity: frameIn,
          transform: `scale(${0.95 + 0.05 * frameIn})`,
          boxShadow: `0 ${18 * frameIn}px ${40 * frameIn}px rgba(0,0,0,0.18)`,
        }}
      >
        {SHOTS.map((s, i) => (
          <Sequence key={s.file} from={starts[i]} durationInFrames={s.frames}>
            <Shot file={s.file} frames={s.frames} first={i === 0} label={s.label} />
          </Sequence>
        ))}
        <Sequence from={END_START}>
          <EndCard />
        </Sequence>
        {/* thin progress line along the bottom edge of the frame */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            bottom: 0,
            height: 5,
            width: `${progress * 100}%`,
            background: '#f2a33a',
            opacity: f < END_START ? 0.95 : 0,
          }}
        />
      </div>

      {/* title + description: exact lettering from the reference post */}
      <RiseLine name="title_1" box={layout.title_1} at={16} />
      <RiseLine name="title_2" box={layout.title_2} at={22} />
      <FadeLine name="desc_1" box={layout.desc_1} at={32} />
      <FadeLine name="desc_2" box={layout.desc_2} at={36} />
      <FadeLine name="desc_3" box={layout.desc_3} at={40} />

      {/* contact footer */}
      <div style={{position: 'absolute', left: 0, top: layout.footer.y, width: 1080, height: layout.footer.h, overflow: 'hidden'}}>
        <Img
          src={staticFile('assets/footer.png')}
          style={{width: 1080, height: layout.footer.h, transform: `translateY(${(1 - footerIn) * layout.footer.h}px)`}}
        />
      </div>

      <Audio src={staticFile('audio/music.wav')} />
    </AbsoluteFill>
  );
};
