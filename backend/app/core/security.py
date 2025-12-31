from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import bcrypt
from jose import jwt, JWTError
from pydantic import BaseModel

from app.core.config import settings

ALGORITHM = "HS256"


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


def hash_password(password: str) -> str:
    """Hash a password using bcrypt.

    bcrypt has a well-known input limit of 72 bytes. To safely support long
    passphrases (and non-ASCII passwords), we pre-hash with SHA-256 to a fixed
    32-byte value, then run bcrypt on that.

    This still uses bcrypt as the password hashing algorithm, while avoiding
    truncation bugs and runtime errors.
    """
    pw = _bcrypt_input(password)
    salt = bcrypt.gensalt(rounds=settings.BCRYPT_ROUNDS)
    return bcrypt.hashpw(pw, salt).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    pw = _bcrypt_input(password)
    return bcrypt.checkpw(pw, hashed.encode("utf-8"))


def _bcrypt_input(password: str) -> bytes:
    """Prepare input bytes for bcrypt.

    We SHA-256 the UTF-8 password bytes to ensure:
    - length is always <= 72 bytes (bcrypt limit)
    - non-ASCII passwords are handled consistently

    NOTE: We still enforce a reasonable max_length at the schema layer to
    mitigate abuse (very large payloads).
    """
    return hashlib.sha256(password.encode("utf-8")).digest()


def _now() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(subject: str, extra: Optional[dict[str, Any]] = None) -> tuple[str, datetime]:
    """Create a signed JWT access token."""
    expires = _now() + timedelta(minutes=settings.JWT_ACCESS_TTL_MINUTES)
    to_encode: dict[str, Any] = {"sub": subject, "exp": expires, "iat": _now()}
    if extra:
        to_encode.update(extra)
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=ALGORITHM), expires


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT access token."""
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])
    except JWTError as e:
        raise ValueError("Invalid or expired token") from e


def generate_refresh_token() -> str:
    """Generate a refresh token value.

    We store only a hash in DB to reduce risk if DB is exposed.
    """
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def refresh_token_expiry() -> datetime:
    return _now() + timedelta(days=settings.JWT_REFRESH_TTL_DAYS)
