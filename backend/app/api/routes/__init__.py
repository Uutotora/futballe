"""API routers aggregated under a single /api router."""

from fastapi import APIRouter

from app.api.routes import fixtures, health, matches, overview, reference

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(overview.router)
api_router.include_router(reference.router)
api_router.include_router(fixtures.router)
api_router.include_router(matches.router)

__all__ = ["api_router"]
