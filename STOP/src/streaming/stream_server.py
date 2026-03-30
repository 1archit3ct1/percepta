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
