from __future__ import annotations

import uuid
from pydantic import BaseModel, EmailStr, Field
from app.models.user import UserRole


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    ngo_name: str = Field(min_length=2, max_length=200)
    ngo_sector: str | None = Field(default=None, max_length=200)
    ngo_description: str | None = Field(default=None, max_length=5000)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=20, max_length=256)


class UserOut(BaseModel):
    id: uuid.UUID
    email: EmailStr
    role: UserRole
    ngo_id: uuid.UUID | None

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut
