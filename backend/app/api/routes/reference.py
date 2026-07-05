from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import service
from app.schemas.responses import LeagueOut, StandingRow, TeamDetail
from app.services.analytics import AnalyticsService

router = APIRouter(tags=["reference"])


@router.get("/leagues", response_model=list[LeagueOut])
def leagues(svc: AnalyticsService = Depends(service)) -> list[LeagueOut]:
    return svc.leagues()


@router.get("/leagues/{league_id}/standings", response_model=list[StandingRow])
def standings(league_id: str, svc: AnalyticsService = Depends(service)) -> list[StandingRow]:
    rows = svc.standings(league_id)
    if not rows:
        raise HTTPException(status_code=404, detail="League not found")
    return rows


@router.get("/teams/{team_id}", response_model=TeamDetail)
def team(team_id: str, svc: AnalyticsService = Depends(service)) -> TeamDetail:
    detail = svc.team_detail(team_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Team not found")
    return detail
