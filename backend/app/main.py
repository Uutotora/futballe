"""Futballe API — FastAPI application entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import api_router
from app.core.config import get_settings
from app.services.analytics import get_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm the universe + per-league models so the first request is fast.
    get_service().overview()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.version,
        description=(
            "AI football match analytics — Poisson/Dixon-Coles goal model, ELO ratings, "
            "a stacking ensemble and a 100k Monte Carlo simulation. Every prediction is a "
            "probability distribution with confidence intervals and an explanation of the "
            "factors behind it — an analytical tool, not a guarantee of outcomes."
        ),
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_origin_regex=r"https?://localhost(:\d+)?",
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router)

    @app.get("/", include_in_schema=False)
    def root() -> dict:
        return {"name": settings.app_name, "docs": "/docs", "api": "/api"}

    return app


app = create_app()
