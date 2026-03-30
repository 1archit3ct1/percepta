import React from 'react';
interface Props { trackId: number; label: string; }
export default function DetectionBox({ trackId, label }: Props) {
  return (
    <div style={{position:'absolute',top:'20%',left:'10%',width:80,height:100,
                 border:'1.5px solid var(--accent)'}}>
      <span style={{background:'var(--accent)',color:'#fff',
                    fontFamily:'IBM Plex Mono',fontSize:'0.6rem',padding:'0.1rem 0.3rem'}}>
        TRACK ID: {trackId} - {label}
      </span>
    </div>
  );
}
