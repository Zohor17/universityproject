from fastapi import APIRouter
from sqlalchemy import text

from app.core.dependencies import Database

router = APIRouter(tags=["health"])


@router.get("/health", summary="Check API and database")
def health(db: Database) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}
