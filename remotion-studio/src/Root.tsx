import React from 'react';
import {Composition} from 'remotion';
import {TwelveFixes} from './TwelveFixes';
export const RemotionRoot: React.FC = () => (
  <Composition id="TwelveFixes" component={TwelveFixes} durationInFrames={150} fps={30} width={1080} height={1920} />
);
