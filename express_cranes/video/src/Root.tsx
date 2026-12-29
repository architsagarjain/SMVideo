import React from 'react';
import {Composition} from 'remotion';
import {Film, FILM} from './Film';
import {Tail, TAIL} from './Tail';
export const Root: React.FC = () => <><Composition id="Tail" component={Tail} fps={30} width={1080} height={1350} durationInFrames={TAIL} /><Composition id="Film" component={Film} fps={30} width={1080} height={1350} durationInFrames={FILM} /></>;
