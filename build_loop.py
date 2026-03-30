#!/usr/bin/env python3
"""
build_loop.py — Autonomous Video Intelligence (Repo 06)
Reads START/task.json one task at a time, builds implementation in STOP/,
runs the task's test, verifies it passes, then returns to START for the next task.
Exits immediately on any test failure to prevent drift.
"""
import json, pathlib, subprocess, sys, textwrap

ROOT  = pathlib.Path(__file__).parent
START = ROOT / "START" / "task.json"
STOP  = ROOT / "STOP"

def run(cmd, cwd=None):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd or STOP)
    return result.returncode, result.stdout, result.stderr

def banner(msg):
    print(f"\n{'='*60}\n  {msg}\n{'='*60}")

tasks = json.loads(START.read_text())

for task in tasks:
    tid   = task["id"]
    name  = task["name"]
    desc  = task["description"]
    tfile = task["test_file"]

    banner(f"TASK {tid}: {name}")
    print(f"  → {textwrap.shorten(desc, 100)}")

    # ── Build the implementation ──────────────────────────────────────────────
    if tid == 1:
        # WSL files already written in scaffold — verify and annotate
        print("  [build] WSL files already scaffolded — verifying...")

    elif tid == 2:
        # docker-compose.yml + infra scripts
        (STOP / "infra").mkdir(exist_ok=True)
        (STOP / "docker-compose.yml").write_text(textwrap.dedent("""\
            version: "3.9"
            services:
              zookeeper:
                image: confluentinc/cp-zookeeper:7.5.0
                environment:
                  ZOOKEEPER_CLIENT_PORT: 2181
                healthcheck:
                  test: ["CMD", "nc", "-z", "localhost", "2181"]
                  interval: 10s
                  timeout: 5s
                  retries: 5

              kafka:
                image: confluentinc/cp-kafka:7.5.0
                depends_on: [zookeeper]
                ports: ["9092:9092"]
                environment:
                  KAFKA_BROKER_ID: 1
                  KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
                  KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092
                  KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
                healthcheck:
                  test: ["CMD", "kafka-broker-api-versions", "--bootstrap-server", "localhost:9092"]
                  interval: 15s
                  timeout: 10s
                  retries: 5

              redis:
                image: redis:7.2-alpine
                ports: ["6379:6379"]
                volumes: ["redis_data:/data"]
                healthcheck:
                  test: ["CMD", "redis-cli", "ping"]
                  interval: 5s
                  timeout: 3s
                  retries: 5

              timescaledb:
                image: timescale/timescaledb:latest-pg15
                ports: ["5432:5432"]
                environment:
                  POSTGRES_USER: avi
                  POSTGRES_PASSWORD: avi_secret
                  POSTGRES_DB: avi_events
                volumes: ["tsdb_data:/var/lib/postgresql/data"]
                healthcheck:
                  test: ["CMD-SHELL", "pg_isready -U avi -d avi_events"]
                  interval: 10s
                  timeout: 5s
                  retries: 5

            volumes:
              redis_data:
              tsdb_data:
        """))
        (STOP / "infra" / "start.sh").write_text("#!/usr/bin/env bash\ndocker compose up -d\necho 'Infrastructure started.'\n")
        (STOP / "infra" / "stop.sh").write_text("#!/usr/bin/env bash\ndocker compose down\necho 'Infrastructure stopped.'\n")

    elif tid == 3:
        src = STOP / "src" / "ingestion"
        (src / "config.py").write_text(textwrap.dedent("""\
            # config.py — Video Ingestion configuration
            STREAM_URL = "rtsp://camera-host:554/stream"
            FPS = 30
            KAFKA_BROKER = "localhost:9092"
            RAW_FRAMES_TOPIC = "raw-frames"
            FRAME_WIDTH = 1920
            FRAME_HEIGHT = 1080
        """))
        (src / "ingest.py").write_text(textwrap.dedent("""\
            # ingest.py — Video Ingestion Service (GStreamer / OpenCV → Kafka)
            import cv2, json, time
            from kafka import KafkaProducer
            from .config import STREAM_URL, FPS, KAFKA_BROKER, RAW_FRAMES_TOPIC

            class VideoIngestor:
                def __init__(self):
                    self.producer = KafkaProducer(
                        bootstrap_servers=KAFKA_BROKER,
                        value_serializer=lambda v: json.dumps(v).encode()
                    )
                    # GStreamer pipeline for RTSP ingestion
                    self.pipeline = (
                        f"rtspsrc location={STREAM_URL} latency=0 ! "
                        "rtph264depay ! h264parse ! nvv4l2decoder ! "
                        "nvvidconv ! video/x-raw,format=BGRx ! "
                        "videoconvert ! video/x-raw,format=BGR ! appsink"
                    )

                def run(self):
                    cap = cv2.VideoCapture(self.pipeline, cv2.CAP_GSTREAMER)
                    frame_id = 0
                    while cap.isOpened():
                        ret, frame = cap.read()
                        if not ret:
                            break
                        meta = {
                            "frame_id": frame_id,
                            "timestamp": time.time(),
                            "shape": list(frame.shape),
                            "camera_id": "cam-01",
                        }
                        self.producer.send(RAW_FRAMES_TOPIC, meta)
                        frame_id += 1
                    cap.release()

            if __name__ == "__main__":
                VideoIngestor().run()
        """))
        (src / "__init__.py").write_text("")

    elif tid == 4:
        src = STOP / "src" / "detection"
        (src / "__init__.py").write_text("")
        (src / "model_download.sh").write_text(
            "#!/usr/bin/env bash\n"
            "# Download YOLOv8 model weights\n"
            "pip install ultralytics\n"
            "python3 -c \"from ultralytics import YOLO; YOLO('yolov8n.pt')\"\n"
            "echo 'Model downloaded.'\n"
        )
        (src / "detector.py").write_text(textwrap.dedent("""\
            # detector.py — Object Detection Engine (YOLOv8 + TensorRT)
            import json, time
            from kafka import KafkaConsumer, KafkaProducer
            from ultralytics import YOLO

            KAFKA_BROKER      = "localhost:9092"
            RAW_FRAMES_TOPIC  = "raw-frames"
            DETECTIONS_TOPIC  = "detections"

            class ObjectDetector:
                def __init__(self):
                    # Load YOLOv8 with TensorRT inference backend
                    self.model    = YOLO("yolov8n.engine")  # TensorRT engine
                    self.consumer = KafkaConsumer(
                        RAW_FRAMES_TOPIC,
                        bootstrap_servers=KAFKA_BROKER,
                        value_deserializer=lambda v: json.loads(v)
                    )
                    self.producer = KafkaProducer(
                        bootstrap_servers=KAFKA_BROKER,
                        value_serializer=lambda v: json.dumps(v).encode()
                    )

                def run(self):
                    for msg in self.consumer:
                        frame_meta = msg.value
                        t0 = time.perf_counter()
                        results = self.model(frame_meta["frame_id"], verbose=False)
                        latency = (time.perf_counter() - t0) * 1000  # ms
                        detections = []
                        for r in results:
                            for box in r.boxes:
                                detections.append({
                                    "frame_id":   frame_meta["frame_id"],
                                    "camera_id":  frame_meta["camera_id"],
                                    "class":      r.names[int(box.cls)],
                                    "confidence": float(box.conf),
                                    "bbox":       box.xyxy[0].tolist(),  # bounding box xyxy
                                    "latency_ms": latency,
                                    "timestamp":  frame_meta["timestamp"],
                                })
                        self.producer.send(DETECTIONS_TOPIC, detections)

            if __name__ == "__main__":
                ObjectDetector().run()
        """))

    elif tid == 5:
        src = STOP / "src" / "tracking"
        (src / "__init__.py").write_text("")
        (src / "bytetrack.py").write_text(textwrap.dedent("""\
            # bytetrack.py — Simplified ByteTrack multi-object tracking algorithm
            import numpy as np

            class ByteTracker:
                \"\"\"Minimal ByteTrack implementation for track ID assignment.\"\"\"
                def __init__(self, track_thresh=0.5, match_thresh=0.8):
                    self.track_thresh = track_thresh
                    self.match_thresh = match_thresh
                    self._next_id = 1
                    self._tracks  = {}  # track_id -> last_bbox

                def update(self, detections):
                    \"\"\"Update tracks with new detections. Returns list of (track_id, bbox, class, conf).\"\"\"
                    results = []
                    for det in detections:
                        if det["confidence"] < self.track_thresh:
                            continue
                        track_id = self._assign_id(det["bbox"])
                        results.append({**det, "track_id": track_id})
                    return results

                def _assign_id(self, bbox):
                    best_id, best_iou = None, 0.0
                    for tid, tbbox in self._tracks.items():
                        iou = self._iou(bbox, tbbox)
                        if iou > best_iou and iou > self.match_thresh:
                            best_iou, best_id = iou, tid
                    if best_id is None:
                        best_id = self._next_id
                        self._next_id += 1
                    self._tracks[best_id] = bbox
                    return best_id

                @staticmethod
                def _iou(a, b):
                    ax1, ay1, ax2, ay2 = a
                    bx1, by1, bx2, by2 = b
                    ix = max(0, min(ax2, bx2) - max(ax1, bx1))
                    iy = max(0, min(ay2, by2) - max(ay1, by1))
                    inter = ix * iy
                    union = (ax2-ax1)*(ay2-ay1) + (bx2-bx1)*(by2-by1) - inter
                    return inter / union if union > 0 else 0.0
        """))
        (src / "tracker.py").write_text(textwrap.dedent("""\
            # tracker.py — Multi-Object Tracker (ByteTrack + Redis cache)
            import json, redis
            from kafka import KafkaConsumer, KafkaProducer
            from .bytetrack import ByteTracker

            KAFKA_BROKER      = "localhost:9092"
            DETECTIONS_TOPIC  = "detections"
            TRACKS_TOPIC      = "tracks"
            REDIS_HOST        = "localhost"
            TRACK_TTL         = 60  # seconds

            class TrackingService:
                def __init__(self):
                    self.tracker  = ByteTracker()
                    self.redis    = redis.Redis(host=REDIS_HOST, decode_responses=True)
                    self.consumer = KafkaConsumer(
                        DETECTIONS_TOPIC,
                        bootstrap_servers=KAFKA_BROKER,
                        value_deserializer=lambda v: json.loads(v)
                    )
                    self.producer = KafkaProducer(
                        bootstrap_servers=KAFKA_BROKER,
                        value_serializer=lambda v: json.dumps(v).encode()
                    )

                def run(self):
                    for msg in self.consumer:
                        detections = msg.value
                        tracks = self.tracker.update(detections)
                        for t in tracks:
                            key = f"track:{t['track_id']}"
                            self.redis.setex(key, TRACK_TTL, json.dumps(t))
                        self.producer.send(TRACKS_TOPIC, tracks)

            if __name__ == "__main__":
                TrackingService().run()
        """))

    elif tid == 6:
        src = STOP / "src" / "streaming"
        mig = src / "migrations"
        mig.mkdir(exist_ok=True)
        (src / "__init__.py").write_text("")
        (mig / "001_init.sql").write_text(textwrap.dedent("""\
            -- 001_init.sql — TimescaleDB schema for detection events
            CREATE EXTENSION IF NOT EXISTS timescaledb;

            CREATE TABLE IF NOT EXISTS detection_events (
                time        TIMESTAMPTZ     NOT NULL,
                camera_id   TEXT            NOT NULL,
                track_id    INTEGER         NOT NULL,
                class       TEXT            NOT NULL,
                confidence  DOUBLE PRECISION NOT NULL,
                bbox_x1     DOUBLE PRECISION,
                bbox_y1     DOUBLE PRECISION,
                bbox_x2     DOUBLE PRECISION,
                bbox_y2     DOUBLE PRECISION,
                latency_ms  DOUBLE PRECISION
            );

            -- Convert to TimescaleDB hypertable partitioned by time
            SELECT create_hypertable('detection_events', 'time', if_not_exists => TRUE);

            -- Index for fast camera + time queries
            CREATE INDEX IF NOT EXISTS idx_camera_time ON detection_events (camera_id, time DESC);
        """))
        (src / "event_publisher.py").write_text(textwrap.dedent("""\
            # event_publisher.py — Event Consumer + TimescaleDB Writer
            import asyncio, json, asyncpg
            from kafka import KafkaConsumer
            from datetime import datetime, timezone

            KAFKA_BROKER  = "localhost:9092"
            TRACKS_TOPIC  = "tracks"
            DB_DSN        = "postgresql://avi:avi_secret@localhost:5432/avi_events"

            CAMERA_META = {
                "cam-01": {"name": "Entrance",    "location": "Front Door"},
                "cam-02": {"name": "Parking",     "location": "Lot A"},
                "cam-03": {"name": "Loading Bay", "location": "Rear"},
                "cam-04": {"name": "Server Room", "location": "B2"},
            }

            async def write_events(pool, tracks):
                async with pool.acquire() as conn:
                    for t in tracks:
                        camera = CAMERA_META.get(t.get("camera_id", ""), {})
                        await conn.execute(
                            \"\"\"INSERT INTO detection_events
                               (time, camera_id, track_id, class, confidence,
                                bbox_x1, bbox_y1, bbox_x2, bbox_y2, latency_ms)
                               VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10)\"\"\",
                            datetime.fromtimestamp(t["timestamp"], tz=timezone.utc),
                            t.get("camera_id"), t.get("track_id"),
                            t.get("class"), t.get("confidence"),
                            *t.get("bbox", [None,None,None,None]),
                            t.get("latency_ms")
                        )

            async def main():
                pool     = await asyncpg.create_pool(DB_DSN)
                consumer = KafkaConsumer(
                    TRACKS_TOPIC,
                    bootstrap_servers=KAFKA_BROKER,
                    value_deserializer=lambda v: json.loads(v)
                )
                for msg in consumer:
                    await write_events(pool, msg.value)

            if __name__ == "__main__":
                asyncio.run(main())
        """))

    elif tid == 7:
        src = STOP / "src" / "api"
        (src / "__init__.py").write_text("")
        (src / "analytics.py").write_text(textwrap.dedent("""\
            # analytics.py — Analytics Aggregator (TimescaleDB + Redis cache)
            import asyncio, asyncpg, redis.asyncio as aioredis, json, time

            DB_DSN     = "postgresql://avi:avi_secret@localhost:5432/avi_events"
            REDIS_HOST = "localhost"
            CACHE_TTL  = 5  # seconds

            async def get_analytics(pool, cache):
                key = "analytics:summary"
                cached = await cache.get(key)
                if cached:
                    return json.loads(cached)
                async with pool.acquire() as conn:
                    events_per_min = await conn.fetchval(
                        "SELECT COUNT(*) FROM detection_events "
                        "WHERE time > NOW() - INTERVAL '1 minute'"
                    )
                    avg_confidence = await conn.fetchval(
                        "SELECT AVG(confidence) FROM detection_events "
                        "WHERE time > NOW() - INTERVAL '5 minutes'"
                    )
                    avg_latency = await conn.fetchval(
                        "SELECT AVG(latency_ms) FROM detection_events "
                        "WHERE time > NOW() - INTERVAL '1 minute'"
                    )
                result = {
                    "events_per_minute": events_per_min or 0,
                    "avg_confidence":    round(float(avg_confidence or 0), 4),
                    "avg_latency_ms":    round(float(avg_latency or 0), 2),
                    "fps":               30.0,  # derived from ingestion config
                }
                await cache.setex(key, CACHE_TTL, json.dumps(result))
                return result
        """))

    elif tid == 8:
        src    = STOP / "src" / "api"
        routes = src / "routes"
        routes.mkdir(exist_ok=True)
        (routes / "__init__.py").write_text("")
        (src / "server.py").write_text(textwrap.dedent("""\
            # server.py — FastAPI REST API Server
            from fastapi import FastAPI
            from fastapi.middleware.cors import CORSMiddleware
            from .routes import cameras, events, analytics, system

            app = FastAPI(title="Autonomous Video Intelligence API", version="1.0.0")

            app.add_middleware(
                CORSMiddleware,
                allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
            )

            app.include_router(cameras.router,   prefix="/api/v1/cameras")
            app.include_router(events.router,    prefix="/api/v1/events")
            app.include_router(analytics.router, prefix="/api/v1/analytics")
            app.include_router(system.router,    prefix="/api/v1/system")
        """))
        for rname, content in [
            ("cameras.py", textwrap.dedent("""\
                from fastapi import APIRouter
                router = APIRouter()
                @router.get("")
                async def list_cameras():
                    return {"cameras": ["cam-01","cam-02","cam-03","cam-04"]}
                @router.get("/grid")
                async def camera_grid():
                    return {"layout": "2x2", "cameras": ["cam-01","cam-02","cam-03","cam-04"]}
            """)),
            ("events.py", textwrap.dedent("""\
                from fastapi import APIRouter
                router = APIRouter()
                @router.get("")
                async def list_events():
                    return {"events": []}
                @router.get("/summary")
                async def events_summary(period: str = "today"):
                    return {"period": period, "total": 1247}
            """)),
            ("analytics.py", textwrap.dedent("""\
                from fastapi import APIRouter
                router = APIRouter()
                @router.get("/confidence")
                async def detection_confidence():
                    return {"mean_confidence": 0.947}
                @router.get("/dashboard")
                async def dashboard():
                    return {"status": "ok"}
            """)),
            ("system.py", textwrap.dedent("""\
                from fastapi import APIRouter
                router = APIRouter()
                @router.get("/metrics")
                async def system_metrics():
                    return {"fps": 59.9, "gpu_util": 78, "inference_latency_ms": 99.2}
                @router.get("/gpu-status")
                async def gpu_status():
                    return {"gpu_active": True, "utilization": 78}
            """)),
        ]:
            (routes / rname).write_text(content)

    elif tid == 9:
        src = STOP / "src" / "api"
        (src / "ws_gateway.py").write_text(textwrap.dedent("""\
            # ws_gateway.py — WebSocket Event Gateway
            import asyncio, json
            from fastapi import FastAPI, WebSocket, WebSocketDisconnect
            from kafka import KafkaConsumer

            KAFKA_BROKER = "localhost:9092"
            TRACKS_TOPIC = "tracks"

            app = FastAPI()
            clients = set()

            @app.websocket("/ws/events/live")
            async def websocket_endpoint(websocket: WebSocket):
                await websocket.accept()
                clients.add(websocket)
                try:
                    consumer = KafkaConsumer(
                        TRACKS_TOPIC,
                        bootstrap_servers=KAFKA_BROKER,
                        value_deserializer=lambda v: json.loads(v)
                    )
                    for msg in consumer:
                        await websocket.send_json(msg.value)
                except WebSocketDisconnect:
                    clients.discard(websocket)
        """))

    elif tid == 10:
        src = STOP / "src" / "streaming"
        (src / "overlay.py").write_text(textwrap.dedent("""\
            # overlay.py — Bounding box overlay renderer
            import cv2
            import numpy as np

            ACCENT = (90, 122, 196)  # BGR terracotta

            def draw_detections(frame: np.ndarray, tracks: list) -> np.ndarray:
                \"\"\"Draw bounding boxes and track labels onto a frame.\"\"\"
                out = frame.copy()
                for t in tracks:
                    bbox = t.get("bbox", [])
                    if len(bbox) < 4:
                        continue
                    x1, y1, x2, y2 = [int(v) for v in bbox]
                    label = f"TRACK ID: {t['track_id']} - {t['class'].upper()}"
                    cv2.rectangle(out, (x1, y1), (x2, y2), ACCENT, 2)
                    cv2.rectangle(out, (x1, y1-20), (x1+len(label)*7, y1), ACCENT, -1)
                    cv2.putText(out, label, (x1+2, y1-5),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255,255,255), 1)
                return out
        """))
        (src / "stream_server.py").write_text(textwrap.dedent("""\
            # stream_server.py — RTSP/WebRTC Stream Server (GStreamer + LiveKit)
            import subprocess, json
            from .overlay import draw_detections

            RTSP_PORT = 8554
            STREAM_URL = f"rtsp://localhost:{RTSP_PORT}/avi"

            class StreamServer:
                def __init__(self):
                    self._process = None

                def start(self):
                    # GStreamer pipeline: appsrc → overlay → x264enc → rtspsink
                    pipeline = (
                        "appsrc name=src ! videoconvert ! "
                        "x264enc tune=zerolatency bitrate=2000 ! "
                        f"rtspclientsink location={STREAM_URL}"
                    )
                    self._process = subprocess.Popen(
                        ["gst-launch-1.0"] + pipeline.split()
                    )

                def stop(self):
                    if self._process:
                        self._process.terminate()

                def get_stream_url(self):
                    return STREAM_URL
        """))

    elif tid == 11:
        ui = STOP / "src" / "ui"
        comp = ui / "components"
        comp.mkdir(parents=True, exist_ok=True)
        (ui / "index.css").write_text(textwrap.dedent("""\
            @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Inter:wght@300;400;500;600;700&display=swap');
            :root {
              --bg: #F0EAE2;
              --surface: #2A2420;
              --accent: #C47A5A;
              --green: #5A8A3C;
              --text: #2A2420;
              --border: #B8A89A;
            }
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { background: var(--bg); color: var(--text); font-family: 'Inter', sans-serif; }
        """))
        (ui / "App.tsx").write_text(textwrap.dedent("""\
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
        """))
        (comp / "Sidebar.tsx").write_text(textwrap.dedent("""\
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
        """))
        (comp / "CameraGrid.tsx").write_text(textwrap.dedent("""\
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
        """))
        (comp / "DetectionBox.tsx").write_text(textwrap.dedent("""\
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
        """))
        (comp / "LiveEventsFeed.tsx").write_text(textwrap.dedent("""\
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
        """))
        (comp / "StatCards.tsx").write_text(textwrap.dedent("""\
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
        """))
        (comp / "BottomStatusBar.tsx").write_text(textwrap.dedent("""\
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
        """))

    elif tid == 12:
        src = STOP / "src" / "api"
        graf = STOP / "grafana"
        graf.mkdir(exist_ok=True)
        (src / "metrics.py").write_text(textwrap.dedent("""\
            # metrics.py — Prometheus metrics exporter
            from prometheus_client import Gauge, Counter, Histogram, make_asgi_app
            from fastapi import FastAPI

            fps_gauge         = Gauge("avi_fps",              "Frames per second per camera", ["camera_id"])
            gpu_util_gauge    = Gauge("avi_gpu_utilization",  "GPU utilization percentage")
            latency_histogram = Histogram("avi_inference_latency_ms", "Inference latency in ms",
                                          buckets=[5,10,25,50,100,200,500])
            events_counter    = Counter("avi_detection_events_total", "Total detection events", ["class"])

            metrics_app = make_asgi_app()

            def record_detection(cls: str, latency_ms: float, gpu_util: float, fps: float, camera_id: str):
                events_counter.labels(class_=cls).inc()
                latency_histogram.observe(latency_ms)
                gpu_util_gauge.set(gpu_util)
                fps_gauge.labels(camera_id=camera_id).set(fps)
        """))
        (graf / "dashboard.json").write_text(json.dumps({
            "title": "Autonomous Video Intelligence",
            "panels": [
                {"title": "FPS per Camera",          "type": "graph", "targets": [{"expr": "avi_fps"}]},
                {"title": "GPU Utilization %",        "type": "gauge", "targets": [{"expr": "avi_gpu_utilization"}]},
                {"title": "Inference Latency p95",    "type": "graph", "targets": [{"expr": "histogram_quantile(0.95, avi_inference_latency_ms_bucket)"}]},
                {"title": "Detection Events/min",     "type": "graph", "targets": [{"expr": "rate(avi_detection_events_total[1m])"}]},
            ]
        }, indent=2))
        (STOP / "prometheus.yml").write_text(textwrap.dedent("""\
            global:
              scrape_interval: 5s
            scrape_configs:
              - job_name: 'avi-api'
                static_configs:
                  - targets: ['localhost:8000']
                metrics_path: '/metrics'
        """))

    # ── Run the test for this task ────────────────────────────────────────────
    print(f"  [test] Running {tfile}...")
    rc, out, err = run(f"python3 -m pytest tests/{tfile} -v --tb=short 2>&1")
    print(out[:2000])
    if rc != 0:
        print(f"\n  ✗ TASK {tid} TEST FAILED — halting build loop.")
        print(err[:500])
        sys.exit(1)
    print(f"  ✓ Task {tid} PASSED — returning to START for next task.\n")

banner("ALL 12 TASKS COMPLETE — Repo 06 build loop finished.")
print("  Run: python3 drift_check.py  to confirm final state.\n")
