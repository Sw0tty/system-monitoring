from fastapi import APIRouter


router = APIRouter(
    prefix="/app",
    tags=["App"]
)

@router.get("/ping")
async def healthcheck():
    return {"status": "ok", "message": "Сервер работает"}
