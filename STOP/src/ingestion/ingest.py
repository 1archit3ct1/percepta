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
