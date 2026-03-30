from fastapi import APIRouter
router = APIRouter()
@router.get("")
async def list_cameras():
    return {"cameras": ["cam-01","cam-02","cam-03","cam-04"]}
@router.get("/grid")
async def camera_grid():
    return {"layout": "2x2", "cameras": ["cam-01","cam-02","cam-03","cam-04"]}
