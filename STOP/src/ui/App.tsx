import React from 'react';
import Sidebar from './components/Sidebar';
import CameraGrid from './components/CameraGrid';
import LiveEventsFeed from './components/LiveEventsFeed';
import StatCards from './components/StatCards';
import BottomStatusBar from './components/BottomStatusBar';
import './index.css';

export default function App() {
  return (
    <div style={{display:'flex',flexDirection:'column',height:'100vh'}}>
      <div style={{display:'flex',flex:1,overflow:'hidden'}}>
        <Sidebar />
        <CameraGrid />
        <LiveEventsFeed />
        <StatCards />
      </div>
      <BottomStatusBar />
    </div>
  );
}
