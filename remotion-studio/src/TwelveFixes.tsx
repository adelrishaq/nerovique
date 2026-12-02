import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
const C = {ink:'#0b1712', paper:'#f1ebdf', copper:'#c9733d', green:'#1d5a43', mint:'#8fe3b8'};
export const TwelveFixes: React.FC = () => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const title = spring({frame: f, fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{background: C.ink, fontFamily: 'Inter, sans-serif'}}>
      <div style={{position:'absolute', top: 330, width:'100%', textAlign:'center', color: C.paper, fontSize: 96, fontWeight: 900,
        transform: `scale(${title}) translateY(${(1-title)*40}px)`}}>12 questions.<br/><span style={{color: C.copper}}>12 fixes.</span></div>
      <div style={{position:'absolute', top: 680, left: 150, width: 780, display:'grid', gridTemplateColumns:'repeat(4, 1fr)', gap: 24}}>
        {Array.from({length: 12}).map((_, i) => {
          const s = spring({frame: f - 15 - i*3, fps, config:{damping: 12}});
          const flip = interpolate(f, [70 + i*3, 80 + i*3], [0, 1], {extrapolateLeft:'clamp', extrapolateRight:'clamp'});
          return <div key={i} style={{height: 170, borderRadius: 24, background: flip > .5 ? C.green : C.paper, color: flip > .5 ? C.paper : C.ink,
            display:'flex', alignItems:'center', justifyContent:'center', fontSize: 84, fontWeight: 900,
            transform: `scale(${s}) rotateY(${flip*180}deg)`}}><span style={{transform:`rotateY(${flip>.5?180:0}deg)`}}>{flip > .5 ? '✓' : '?'}</span></div>;
        })}
      </div>
    </AbsoluteFill>
  );
};
