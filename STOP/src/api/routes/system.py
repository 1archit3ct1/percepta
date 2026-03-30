from fastapi import APIRouter
router = APIRouter()
@router.get("/metrics")
async def system_metrics():
    return {"fps": 59.9, "gpu_util": 78, "inference_latency_ms": 99.2}
@router.get("/gpu-status")
async def gpu_status():
    return {"gpu_active": True, "utilization": 78}
