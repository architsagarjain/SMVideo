import React from 'react';
import {Composition, Still} from 'remotion';
import {AerialInfra, DURATION} from './AerialInfra';
import {Countries, Fleet, Intro, People} from './v2/scenes';

export const Root: React.FC = () => (
  <>
    <Composition id="AerialInfra" component={AerialInfra} durationInFrames={DURATION} fps={30} width={1080} height={1350} />
    {Object.entries({Intro, Fleet, Countries, People}).map(([id, c]) => <Still key={id} id={id} component={c} width={1080} height={1350} />)}
  </>
);
