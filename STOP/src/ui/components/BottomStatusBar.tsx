import React from 'react';
export default function BottomStatusBar() {
  return (
    <div style={{height:36,background:'var(--bg)',borderTop:'1px solid var(--border)',
                 display:'flex',alignItems:'center',padding:'0 1rem',
                 fontFamily:'IBM Plex Mono',fontSize:'0.72rem',gap:'2rem'}}>
      <span style={{fontWeight:600,textTransform:'uppercase',marginRight:'auto'}}>
        Autonomous Video Intelligence
      </span>
      <span>~ FPS: 59.9</span>
      <span>⚙ GPU UTIL: 78%</span>
      <span>✦ KAFKA LAG: 2ms</span>
    </div>
  );
}
