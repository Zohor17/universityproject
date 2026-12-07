from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select

from app.core.auth import CurrentUser
from app.core.dependencies import Database
from app.core.security import create_token_pair, decode_token, hash_password, verify_password
from app.models import Profile, User
from app.schemas.auth import RefreshRequest, RegisterRequest, TokenPair, UserRead

router = APIRouter(prefix="/auth", tags=["authentication"])
FormCredentials = Annotated[OAuth2PasswordRequestForm, Depends()]


def user_read(user: User) -> UserRead:
    return UserRead(
        id=str(user.id),
        email=user.email,
        role=user.role,
        display_name=user.profile.display_name if user.profile else "",
    )


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Database) -> UserRead:
    email = str(payload.email).casefold()
    if db.scalar(select(User.id).where(func.lower(User.email) == email)) is not None:
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=email, password_hash=hash_password(payload.password), role="member")
    user.profile = Profile(display_name=payload.display_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user_read(user)


@router.post("/token", response_model=TokenPair)
def issue_token(form: FormCredentials, db: Database) -> dict[str, str | int]:
    user = db.scalar(select(User).where(func.lower(User.email) == form.username.casefold()))
    if user is None or not user.is_active or not verify_password(form.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return create_token_pair(str(user.id), user.role)


@router.post("/refresh", response_model=TokenPair)
def refresh_token(payload: RefreshRequest, db: Database) -> dict[str, str | int]:
    decoded = decode_token(payload.refresh_token, "refresh")
    if decoded is None:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    try:
        user_id = UUID(str(decoded["sub"]))
    except ValueError as error:
        raise HTTPException(status_code=401, detail="Invalid refresh subject") from error
    user = db.scalar(select(User).where(User.id == user_id, User.is_active.is_(True)))
    if user is None:
        raise HTTPException(status_code=401, detail="Account is unavailable")
    return create_token_pair(str(user.id), user.role)


@router.get("/me", response_model=UserRead)
def get_me(user: CurrentUser) -> UserRead:
    return user_read(user)
