from __future__ import annotations

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import configure_logging
from app.core.db import engine, Base, get_db
from app.utils.rate_limit import rate_limit

# Import models for metadata
from app import models  # noqa: F401

from app.api.v1.auth import router as auth_router
from app.api.v1.ngos import router as ngos_router
from app.api.v1.donors import router as donors_router
from app.api.v1.proposals import router as proposals_router


def create_app() -> FastAPI:
    configure_logging(settings.DEBUG)

    app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Health check (no auth)
    @app.get("/healthz")
    async def healthz(db: AsyncSession = Depends(get_db)) -> dict:
        await db.execute(text("SELECT 1"))
        return {"status": "ok"}

    # Create tables in dev for convenience. In production, use Alembic migrations.
    @app.on_event("startup")
    async def _startup() -> None:
        if settings.ENV == "dev":
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

    # Versioned API
    app.include_router(auth_router, prefix="/api/v1", tags=["auth"], dependencies=[Depends(rate_limit)])
    app.include_router(ngos_router, prefix="/api/v1", tags=["ngos"], dependencies=[Depends(rate_limit)])
    app.include_router(donors_router, prefix="/api/v1", tags=["donors"], dependencies=[Depends(rate_limit)])
    app.include_router(proposals_router, prefix="/api/v1", tags=["proposals"], dependencies=[Depends(rate_limit)])

    return app


app = create_app()
