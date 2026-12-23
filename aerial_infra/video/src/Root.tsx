import React from 'react';
import {Composition} from 'remotion';
import {AerialInfra, DURATION} from './AerialInfra';

export const Root: React.FC = () => (
  <Composition id="AerialInfra" component={AerialInfra} durationInFrames={DURATION} fps={30} width={1080} height={1350} />
);
