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
                """INSERT INTO detection_events
                   (time, camera_id, track_id, class, confidence,
                    bbox_x1, bbox_y1, bbox_x2, bbox_y2, latency_ms)
                   VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10)""",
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
