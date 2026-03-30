import React, { useState } from 'react';
import DetectionBox from './DetectionBox';
const CAMERAS = ['cam-01','cam-02','cam-03','cam-04'];
export default function CameraGrid() {
  const [layout, setLayout] = useState<'2x2'|'3x2'>('2x2');
  return (
    <div style={{flex:1,padding:'1rem'}}>
      <div style={{display:'flex',gap:'0.5rem',marginBottom:'0.5rem'}}>
        <button onClick={()=>setLayout('2x2')}>2x2</button>
        <button onClick={()=>setLayout('3x2')}>3x2</button>
      </div>
      <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:'0.5rem'}}>
        {CAMERAS.map(id => (
          <div key={id} style={{background:'var(--surface)',borderRadius:4,minHeight:180,position:'relative'}}>
            <div style={{padding:'0.3rem 0.6rem',color:'#E8E0D6',fontFamily:'IBM Plex Mono',fontSize:'0.72rem'}}>{id.toUpperCase()}</div>
            <DetectionBox trackId={2345} label="PERSON" />
          </div>
        ))}
      </div>
    </div>
  );
}
