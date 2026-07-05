"""Analytics service — the application layer the API talks to.

Wraps the data store and the prediction engine, caches deterministic
predictions, and assembles the composite payloads the frontend consumes (match
page, home overview, fixture cards). Returns Pydantic response schemas.
"""

from __future__ import annotations

import zlib
from functools import lru_cache

import numpy as np

from app.core.config import get_settings
from app.data.store import DataStore, get_store
from app.domain.entities import Fixture
from app.ml.engine import PredictionEngine
from app.ml.features import summarise_form
from app.ml.results import PredictionResult
from app.schemas.responses import (
    FixtureCard,
    FixtureOut,
    LeagueOut,
    MatchPage,
    Overview,
    PlatformStats,
    PredictionOut,
    ShotOut,
    StandingRow,
    TeamDetail,
    TeamSummary,
    TrendingTeam,
)
from app.services import mappers


class AnalyticsService:
    def __init__(self, store: DataStore, engine: PredictionEngine) -> None:
        self.store = store
        self.engine = engine
        self.settings = get_settings()
        self._pred_cache: dict[str, PredictionResult] = {}
        self._overview_cache: Overview | None = None

    # -- Primitives --------------------------------------------------------
    def _elo(self, team) -> float:
        return self.engine.elo_rating(team.league_id, team.id)

    def team_summary(self, team_id: str) -> TeamSummary:
        team = self.store.team(team_id)
        return mappers.team_summary(team, self._elo(team))

    def _form(self, team_id: str):
        return summarise_form(team_id, self.store.team_recent(team_id, 8))

    def prediction(self, fixture_id: str) -> PredictionResult:
        if fixture_id not in self._pred_cache:
            self._pred_cache[fixture_id] = self.engine.predict(fixture_id)
        return self._pred_cache[fixture_id]

    # -- Reference data ----------------------------------------------------
    def leagues(self) -> list[LeagueOut]:
        return [mappers.league_out(lg) for lg in self.store.leagues()]

    def standings(self, league_id: str) -> list[StandingRow]:
        rows = self.store.standings(league_id)
        return [mappers.standing_row(r, self.team_summary(r["team_id"])) for r in rows]

    def team_detail(self, team_id: str) -> TeamDetail | None:
        team = self.store.team(team_id)
        if not team:
            return None
        return mappers.team_detail(team, self._elo(team), self._form(team_id))

    # -- Fixtures ----------------------------------------------------------
    def _fixture_out(self, f: Fixture) -> FixtureOut:
        lg = self.store.league(f.league_id)
        return mappers.fixture_out(f, lg.name if lg else f.league_id,
                                   self.team_summary(f.home_id), self.team_summary(f.away_id))

    def fixture_card(self, f: Fixture) -> FixtureCard:
        r = self.prediction(f.id)
        over25 = next(t.over for t in r.totals if t.line == 2.5)
        return FixtureCard(
            fixture=self._fixture_out(f),
            outcome=mappers._outcome(r.outcome),
            expected_home_goals=r.expected_home_goals,
            expected_away_goals=r.expected_away_goals,
            most_likely_score=mappers._score(r.most_likely_score),
            confidence=r.confidence, btts_yes=round(r.btts_yes, 4), over_2_5=round(over25, 4),
        )

    def fixtures(self, league_id: str | None = None) -> list[FixtureCard]:
        fixtures = self.store.all_fixtures()
        if league_id:
            fixtures = [f for f in fixtures if f.league_id == league_id]
        return [self.fixture_card(f) for f in fixtures]

    def prediction_out(self, fixture_id: str) -> PredictionOut:
        return mappers.prediction_out(self.prediction(fixture_id))

    # -- Match page --------------------------------------------------------
    def match_page(self, fixture_id: str) -> MatchPage | None:
        f = self.store.fixture(fixture_id)
        if not f:
            return None
        home = self.store.team(f.home_id)
        away = self.store.team(f.away_id)
        r = self.prediction(fixture_id)

        standings = {row["team_id"]: row["position"] for row in self.store.standings(f.league_id)}

        def recent(team_id: str, n: int = 5):
            out = []
            for m in reversed(self.store.team_recent(team_id, n)):
                out.append(mappers.played_match_out(
                    m, self.team_summary(m.home_id), self.team_summary(m.away_id)))
            return out

        h2h = [mappers.played_match_out(m, self.team_summary(m.home_id), self.team_summary(m.away_id))
               for m in self.store.head_to_head(f.home_id, f.away_id)]

        return MatchPage(
            fixture=self._fixture_out(f),
            home=mappers.team_detail(home, self._elo(home), self._form(home.id)),
            away=mappers.team_detail(away, self._elo(away), self._form(away.id)),
            home_position=standings.get(f.home_id),
            away_position=standings.get(f.away_id),
            prediction=mappers.prediction_out(r),
            head_to_head=h2h,
            home_recent=recent(f.home_id),
            away_recent=recent(f.away_id),
            shot_map=_shot_map(fixture_id, r.expected_home_goals, r.expected_away_goals),
        )

    # -- Overview (home page) ---------------------------------------------
    def overview(self) -> Overview:
        if self._overview_cache is not None:
            return self._overview_cache

        cards = [self.fixture_card(f) for f in self.store.all_fixtures()]
        important = {"title_decider", "derby", "high", "relegation_sixpointer"}
        featured = sorted(
            [c for c in cards if c.fixture.importance in important],
            key=lambda c: c.confidence, reverse=True,
        )[:4] or sorted(cards, key=lambda c: c.confidence, reverse=True)[:4]
        top_predictions = sorted(cards, key=lambda c: c.confidence, reverse=True)[:6]

        trending = []
        for team in self.store.all_teams():
            form = self._form(team.id)
            lg = self.store.league(team.league_id)
            trending.append(TrendingTeam(team=self.team_summary(team.id),
                                         league_name=lg.name if lg else "",
                                         form=mappers.form_out(form), elo=round(self._elo(team), 1)))
        trending.sort(key=lambda t: (t.form.form_index, t.elo), reverse=True)
        trending = trending[:6]

        recent_matches = sorted(
            (m for lg in self.store.leagues() for m in self.store.league_history(lg.id)),
            key=lambda m: m.kickoff, reverse=True,
        )[:8]
        recent_results = [mappers.played_match_out(
            m, self.team_summary(m.home_id), self.team_summary(m.away_id)) for m in recent_matches]

        stats = PlatformStats(
            leagues=len(self.store.leagues()),
            teams=len(self.store.all_teams()),
            players=sum(len(t.players) for t in self.store.all_teams()),
            matches_analyzed=sum(len(self.store.league_history(lg.id)) for lg in self.store.leagues()),
            fixtures_upcoming=len(self.store.all_fixtures()),
            monte_carlo_per_match=self.settings.monte_carlo_sims,
            models=6,
        )
        self._overview_cache = Overview(stats=stats, featured=featured,
                                        top_predictions=top_predictions, trending=trending,
                                        recent_results=recent_results)
        return self._overview_cache


def _shot_map(fixture_id: str, lam_home: float, lam_away: float) -> list[ShotOut]:
    """Deterministic expected shot map for the fixture (used by the pitch viz).

    Shots cluster toward the box with realistic per-shot xG; totals scale with
    each side's expected goals. ``x`` is progress toward the opponent goal
    (0..100), ``y`` is pitch width (0..100). Seeded by the fixture id so the map
    is stable across requests.
    """
    rng = np.random.default_rng(zlib.crc32(fixture_id.encode()) & 0xFFFFFFFF)
    shots: list[ShotOut] = []
    for team, lam in (("home", lam_home), ("away", lam_away)):
        n = int(np.clip(round(lam / 0.11), 4, 20))
        for _ in range(n):
            # Distance from goal: mostly close, occasionally long-range.
            dist = float(np.clip(rng.beta(2.0, 3.2) * 42, 2, 42))
            x = 100 - dist
            y = float(np.clip(rng.normal(50, 16), 4, 96))
            # xG falls with distance and lateral angle.
            angle_pen = abs(y - 50) / 50
            xg = float(np.clip(0.9 * np.exp(-dist / 12) * (1 - 0.55 * angle_pen)
                               * rng.uniform(0.6, 1.2), 0.01, 0.92))
            shots.append(ShotOut(x=round(x, 1), y=round(y, 1), xg=round(xg, 3), team=team))
    return shots


@lru_cache
def get_service() -> AnalyticsService:
    store = get_store()
    return AnalyticsService(store, PredictionEngine(store))
