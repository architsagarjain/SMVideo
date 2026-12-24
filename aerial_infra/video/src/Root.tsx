import React from 'react';
import {Composition} from 'remotion';
import {Film as FilmV2, FILM} from './v2/Film';
import {Film} from './v3/Film';

const size = {fps: 30, width: 1080, height: 1350, durationInFrames: FILM};
export const Root: React.FC = () => <>
  <Composition id="FilmV2" component={FilmV2} {...size} />
  <Composition id="Film" component={Film} {...size} />
</>;
