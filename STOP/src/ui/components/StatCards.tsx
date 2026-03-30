import React from 'react';
const STATS = [
  { val: '4',      label: 'Active Cameras',       sub: 'Streams currently processing' },
  { val: '1,247',  label: 'Events Today',         sub: 'Total detections since 00:00' },
  { val: '99.2ms', label: 'Inference Latency',    sub: 'Average model processing time' },
  { val: '94.7%',  label: 'Detection Confidence', sub: 'Mean score across all events' },
];
export default function StatCards() {
  return (
    <div style={{width:260,borderLeft:'1px solid var(--border)',display:'flex',flexDirection:'column'}}>
      {STATS.map(s => (
        <div key={s.label} style={{flex:1,display:'flex',flexDirection:'column',
                                   alignItems:'center',justifyContent:'center',
                                   borderBottom:'1px solid var(--border)',padding:'1rem'}}>
          <div style={{fontSize:'2.4rem',fontWeight:300}}>{s.val}</div>
          <div style={{fontSize:'0.72rem',fontWeight:700,letterSpacing:'0.12em',
                       textTransform:'uppercase',marginTop:'0.3rem'}}>{s.label}</div>
          <div style={{fontSize:'0.65rem',color:'var(--border)',marginTop:'0.15rem'}}>{s.sub}</div>
        </div>
      ))}
    </div>
  );
}
