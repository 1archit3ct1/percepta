from fastapi import APIRouter
router = APIRouter()
@router.get("")
async def list_events():
    return {"events": []}
@router.get("/summary")
async def events_summary(period: str = "today"):
    return {"period": period, "total": 1247}
