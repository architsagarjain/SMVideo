import React from 'react';
import {Composition} from 'remotion';
import {Film as FilmV2, FILM as FILM2} from './v2/Film';
import {Film, FILM} from './v3/Film';

const size = {fps: 30, width: 1080, height: 1350};
export const Root: React.FC = () => <>
  <Composition id="FilmV2" component={FilmV2} {...size} durationInFrames={FILM2} />
  <Composition id="Film" component={Film} {...size} durationInFrames={FILM} />
</>;
