import React from 'react';
import {Composition} from 'remotion';
import {Film, FILM} from './v2/Film';

export const Root: React.FC = () => <Composition id="Film" component={Film} durationInFrames={FILM} fps={30} width={1080} height={1350} />;
