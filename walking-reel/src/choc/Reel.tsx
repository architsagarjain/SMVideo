import React from 'react';
import {AdReel} from '../ads/AdReel';
import {choc} from './config';
import {CommentPill, HIDE, Intro, RankCards} from './graphics';
import {Board, Broll, SugarCubes} from './board';

export const ChocReel: React.FC = () => (
  <AdReel a={{...choc, pills: HIDE.map((w) => ({start: w.start, end: w.end, items: []})), layers: <><RankCards /><CommentPill /></>, topLayers: <><Broll /><Intro /><SugarCubes /><Board /></>}} />
);
