from fastapi import APIRouter
router = APIRouter()
@router.get("/confidence")
async def detection_confidence():
    return {"mean_confidence": 0.947}
@router.get("/dashboard")
async def dashboard():
    return {"status": "ok"}
