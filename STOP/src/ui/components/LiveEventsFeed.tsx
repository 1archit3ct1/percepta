import React, { useEffect, useState } from 'react';
interface Event { time: string; camera: string; type: string; confidence: number; }
export default function LiveEventsFeed() {
  const [events, setEvents] = useState<Event[]>([]);
  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/events/live');
    ws.onmessage = (e) => {
      const data = JSON.parse(e.data);
      setEvents(prev => [data, ...prev].slice(0, 50));
    };
    return () => ws.close();
  }, []);
  return (
    <div style={{width:300,borderLeft:'1px solid var(--border)',overflow:'auto'}}>
      <div style={{padding:'0.75rem',fontWeight:700,textTransform:'uppercase'}}>Live Events</div>
      {events.map((ev,i) => (
        <div key={i} style={{display:'grid',gridTemplateColumns:'70px 60px 1fr 44px',
                             padding:'0.35rem 0.8rem',borderBottom:'1px solid rgba(184,168,154,.3)'}}>
          <span style={{fontFamily:'IBM Plex Mono',fontSize:'0.72rem',color:'var(--border)'}}>{ev.time}</span>
          <span style={{fontFamily:'IBM Plex Mono',fontSize:'0.72rem',color:'var(--accent)'}}>{ev.camera}</span>
          <span style={{fontSize:'0.74rem',textTransform:'uppercase'}}>{ev.type}</span>
          <span style={{fontFamily:'IBM Plex Mono',color:'var(--green)'}}>{(ev.confidence*100).toFixed(1)}%</span>
        </div>
      ))}
    </div>
  );
}
