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
