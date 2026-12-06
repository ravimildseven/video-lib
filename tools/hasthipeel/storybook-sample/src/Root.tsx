import React from 'react';
import { Composition } from 'remotion';
import { Scene } from './Scene';
export const Root: React.FC = () => (
  <Composition id="HasthiSample" component={Scene} width={1080} height={1920} fps={30} durationInFrames={360} />
);
