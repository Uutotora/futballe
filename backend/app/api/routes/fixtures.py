from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import service
from app.schemas.responses import FixtureCard, PredictionOut
from app.services.analytics import AnalyticsService

router = APIRouter(tags=["fixtures"])


@router.get("/fixtures", response_model=list[FixtureCard], summary="Upcoming fixtures with predictions")
def fixtures(
    league: str | None = Query(default=None, description="Filter by league id"),
    svc: AnalyticsService = Depends(service),
) -> list[FixtureCard]:
    return svc.fixtures(league)


@router.get("/fixtures/{fixture_id}/prediction", response_model=PredictionOut)
def fixture_prediction(fixture_id: str, svc: AnalyticsService = Depends(service)) -> PredictionOut:
    if svc.store.fixture(fixture_id) is None:
        raise HTTPException(status_code=404, detail="Fixture not found")
    return svc.prediction_out(fixture_id)
