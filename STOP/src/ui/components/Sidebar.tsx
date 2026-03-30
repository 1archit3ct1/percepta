import React from 'react';
export default function Sidebar() {
  return (
    <nav style={{width:170,borderRight:'1px solid var(--border)',padding:'0.8rem 0'}}>
      <div className="sb-section">Cameras</div>
      <a className="sb-item active">Camera Grid</a>
      <a className="sb-item">PTZ Controls</a>
      <a className="sb-item">Heatmaps</a>
    </nav>
  );
}
