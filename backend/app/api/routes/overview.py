from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import service
from app.schemas.responses import Overview
from app.services.analytics import AnalyticsService

router = APIRouter(tags=["overview"])


@router.get("/overview", response_model=Overview, summary="Home dashboard payload")
def get_overview(svc: AnalyticsService = Depends(service)) -> Overview:
    """Platform stats, featured & top-confidence predictions, trending teams and
    the latest results — everything the landing page needs in one call."""
    return svc.overview()
