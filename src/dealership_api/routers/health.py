from fastapi import APIRouter
from sqlalchemy import text

from dealership_api.dependencies import SessionDep

router = APIRouter(tags=["Health"])

@router.get("/", status_code=200)
def api_running() -> dict[str, str]:
    return {
        "message": "Dealership API is running"
    }


@router.get("/health/db")
async def check_db_health(session: SessionDep) -> dict[str, str]:
    await session.execute(text("SELECT 1"))
    return {"database": "connected"}