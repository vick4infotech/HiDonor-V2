from __future__ import annotations

from fastapi import Request, HTTPException, status
from app.core.redis_client import get_redis
from app.core.config import settings


async def rate_limit(request: Request) -> None:
    """Simple Redis-backed rate limiter.

    Keyed by IP + path. For authenticated routes you could also include user_id.
    This is intentionally straightforward and easy to audit.
    """
    redis = get_redis()
    ip = request.client.host if request.client else "unknown"
    path = request.url.path
    key = f"rl:{ip}:{path}"

    # INCR + set window expiry only on first hit
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, settings.RATE_LIMIT_WINDOW_SECONDS)

    if count > settings.RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please slow down.",
        )
