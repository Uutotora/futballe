from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import service
from app.schemas.responses import MatchPage
from app.services.analytics import AnalyticsService

router = APIRouter(tags=["matches"])


@router.get("/matches/{fixture_id}", response_model=MatchPage,
            summary="Full match analysis page payload")
def match_page(fixture_id: str, svc: AnalyticsService = Depends(service)) -> MatchPage:
    """Everything the match page renders: fixture, both squads with form and
    absences, standings context, head-to-head, recent results, the expected shot
    map and the full probabilistic prediction (1X2, totals, BTTS, score matrix,
    Monte Carlo, model comparison, factor attribution and the AI narrative)."""
    page = svc.match_page(fixture_id)
    if page is None:
        raise HTTPException(status_code=404, detail="Fixture not found")
    return page
