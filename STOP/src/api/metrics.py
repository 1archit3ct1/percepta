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
