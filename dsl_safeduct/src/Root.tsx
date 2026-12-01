import React from 'react';
import {Composition} from 'remotion';
import {DslSafeduct, TOTAL_FRAMES} from './DslSafeduct';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="DslSafeduct"
    component={DslSafeduct}
    durationInFrames={TOTAL_FRAMES}
    fps={30}
    width={1080}
    height={1080}
  />
);
