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
