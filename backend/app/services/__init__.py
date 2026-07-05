"""Application service layer — orchestrates the domain, data and ML layers."""

from app.services.analytics import AnalyticsService, get_service

__all__ = ["AnalyticsService", "get_service"]
