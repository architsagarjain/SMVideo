import React from 'react';
import {AdReel} from '../ads/AdReel';
import {choc} from './config';
import {CommentPill, HIDE, Intro} from './graphics';
import {Board, Broll, MythBars, SugarCubes} from './board';

export const ChocReel: React.FC = () => (
  <AdReel a={{...choc, pills: HIDE.map((w) => ({start: w.start, end: w.end, items: []})), layers: <><CommentPill /></>, topLayers: <><Broll /><Intro /><SugarCubes /><MythBars /><Board /></>}} />
);
