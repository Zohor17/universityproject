from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.core.auth import CurrentUser, require_librarian
from app.core.dependencies import Database
from app.models import Profile
from app.schemas.auth import ProfileRead

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("/{profile_id}", response_model=ProfileRead)
def get_profile(profile_id: int, db: Database, user: CurrentUser) -> Profile:
    profile = db.scalar(select(Profile).where(Profile.id == profile_id))
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    if profile.user_id != user.id and user.role != "librarian":
        raise HTTPException(status_code=403, detail="You cannot access another reader's profile")
    return profile


@router.get("/", response_model=list[ProfileRead], dependencies=[Depends(require_librarian)])
def list_profiles(db: Database) -> list[Profile]:
    return list(db.scalars(select(Profile).order_by(Profile.id)).all())
