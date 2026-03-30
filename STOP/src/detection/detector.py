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
