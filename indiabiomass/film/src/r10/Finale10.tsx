import React from 'react';
import { AbsoluteFill } from 'remotion';
import { useBrandFonts } from '../components/Fonts';
import { S7Finale } from '../scenes/S7Finale';
import { FINALE_LEN } from '../r8/common8';

/** The shared end cut on its own, for the animated reels drawn outside Remotion (reels10). */
export const Finale10: React.FC = () => { useBrandFonts(); return <AbsoluteFill><S7Finale /></AbsoluteFill>; };
export const FINALE10_FRAMES = FINALE_LEN;
