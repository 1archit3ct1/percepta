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
