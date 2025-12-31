from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
    refresh_token_expiry,
)
from app.models.user import UserRole
from app.repositories.user_repo import UserRepository
from app.repositories.ngo_repo import NGORepository
from app.repositories.refresh_token_repo import RefreshTokenRepository
from app.schemas.auth import RegisterRequest, LoginRequest, RefreshRequest, TokenResponse, UserOut
from app.schemas.common import Message
from app.api.deps import get_current_user


router = APIRouter()


@router.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    """Register a new NGO + admin user."""
    user_repo = UserRepository(db)
    if await user_repo.get_by_email(payload.email):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    ngo = await NGORepository(db).create(payload.ngo_name, payload.ngo_sector, payload.ngo_description)
    user = await user_repo.create(email=payload.email, password_hash=hash_password(payload.password), role=UserRole.admin)
    await user_repo.set_ngo(user, ngo.id)

    # Token pair
    access, exp = create_access_token(
        subject=str(user.id),
        extra={"role": user.role.value, "ngo_id": str(user.ngo_id) if user.ngo_id else None},
    )
    refresh = generate_refresh_token()
    await RefreshTokenRepository(db).create(user.id, hash_refresh_token(refresh), refresh_token_expiry())

    await db.commit()
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.JWT_ACCESS_TTL_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


@router.post("/auth/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    user_repo = UserRepository(db)
    user = await user_repo.get_by_email(payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")

    access, exp = create_access_token(
        subject=str(user.id),
        extra={"role": user.role.value, "ngo_id": str(user.ngo_id) if user.ngo_id else None},
    )
    refresh = generate_refresh_token()
    await RefreshTokenRepository(db).create(user.id, hash_refresh_token(refresh), refresh_token_expiry())

    await db.commit()
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.JWT_ACCESS_TTL_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


@router.post("/auth/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    repo = RefreshTokenRepository(db)
    token_hash = hash_refresh_token(payload.refresh_token)
    rec = await repo.get_valid(token_hash)
    if not rec:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    user = await UserRepository(db).get(rec.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    # Rotate refresh token
    await repo.revoke(rec)
    new_refresh = generate_refresh_token()
    await repo.create(user.id, hash_refresh_token(new_refresh), refresh_token_expiry())

    access, exp = create_access_token(
        subject=str(user.id),
        extra={"role": user.role.value, "ngo_id": str(user.ngo_id) if user.ngo_id else None},
    )
    await db.commit()
    return TokenResponse(
        access_token=access,
        refresh_token=new_refresh,
        expires_in=settings.JWT_ACCESS_TTL_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


@router.post("/auth/logout", response_model=Message)
async def logout(payload: RefreshRequest, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> Message:
    """Logout by revoking a refresh token."""
    repo = RefreshTokenRepository(db)
    token_hash = hash_refresh_token(payload.refresh_token)
    rec = await repo.get_valid(token_hash)
    if rec:
        await repo.revoke(rec)
        await db.commit()
    return Message(message="Logged out")
