"""FastAPI dependencies."""

from __future__ import annotations

from app.services.analytics import AnalyticsService, get_service


def service() -> AnalyticsService:
    return get_service()
