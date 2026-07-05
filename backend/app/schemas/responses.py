"""Pydantic v2 response schemas — the stable public API contract.

Mirrored one-to-one by the frontend's TypeScript types in
``frontend/lib/types.ts``.
"""

from __future__ import annotations

from pydantic import BaseModel


# -- Reference entities ----------------------------------------------------
class VenueOut(BaseModel):
    name: str
    city: str
    capacity: int


class WeatherOut(BaseModel):
    type: str
    temperature_c: float
    wind_kph: float
    humidity: float
    precipitation_mm: float


class LeagueOut(BaseModel):
    id: str
    name: str
    country: str
    tier: int
    season: str
    team_count: int


class TeamSummary(BaseModel):
    id: str
    name: str
    short_name: str
    league_id: str
    primary_color: str
    secondary_color: str
    elo: float | None = None


class PlayerOut(BaseModel):
    id: str
    name: str
    position: str
    age: int
    market_value_m: float
    rating: float
    minutes: int
    goals: int
    assists: int
    xg: float
    xa: float
    xgi_per_90: float
    available: bool
    unavailable_reason: str | None = None


class FormOut(BaseModel):
    results: str
    played: int
    points: int
    ppg: float
    goals_for: int
    goals_against: int
    xg_for: float
    xg_against: float
    form_index: float


class TeamDetail(TeamSummary):
    venue: VenueOut
    founded: int
    squad_value_m: float
    avg_age: float
    attack_strength: float
    defense_strength: float
    home_advantage: float
    form: FormOut
    players: list[PlayerOut]
    key_absences: list[PlayerOut]


class StandingRow(BaseModel):
    position: int
    team: TeamSummary
    played: int
    won: int
    drawn: int
    lost: int
    gf: int
    ga: int
    gd: int
    points: int
    xg: float
    xga: float


# -- Matches ---------------------------------------------------------------
class MatchStatsOut(BaseModel):
    goals: int
    xg: float
    shots: int
    shots_on_target: int
    possession: float
    pass_accuracy: float
    passes: int
    corners: int
    fouls: int
    yellow_cards: int
    red_cards: int
    offsides: int
    saves: int
    tackles: int
    interceptions: int


class PlayedMatchOut(BaseModel):
    id: str
    league_id: str
    matchday: int
    kickoff: str
    home: TeamSummary
    away: TeamSummary
    home_stats: MatchStatsOut
    away_stats: MatchStatsOut
    result: str


class FixtureOut(BaseModel):
    id: str
    league_id: str
    league_name: str
    matchday: int
    kickoff: str
    home: TeamSummary
    away: TeamSummary
    venue: VenueOut
    weather: WeatherOut
    referee: str
    importance: str
    home_rest_days: int
    away_rest_days: int
    status: str


# -- Prediction ------------------------------------------------------------
class IntervalOut(BaseModel):
    value: float
    low: float
    high: float


class OutcomeOut(BaseModel):
    home: float
    draw: float
    away: float


class TotalsOut(BaseModel):
    line: float
    over: float
    under: float


class CorrectScoreOut(BaseModel):
    home_goals: int
    away_goals: int
    probability: float


class ModelComparisonOut(BaseModel):
    name: str
    home: float
    draw: float
    away: float
    log_loss_cv: float
    weight: float


class FactorOut(BaseModel):
    name: str
    label: str
    delta_home_win: float
    home_multiplier: float
    away_multiplier: float
    note: str


class DangerPlayerOut(BaseModel):
    id: str
    name: str
    team_id: str
    position: str
    threat: float
    xgi_per_90: float
    goals: int
    assists: int
    rating: float


class MonteCarloOut(BaseModel):
    simulations: int
    outcome: OutcomeOut
    outcome_ci: dict[str, IntervalOut]
    btts_yes: IntervalOut
    over_2_5: IntervalOut
    expected_home_goals: float
    expected_away_goals: float
    top_scorelines: list[CorrectScoreOut]


class PredictionOut(BaseModel):
    fixture_id: str
    generated_at: str
    expected_home_goals: float
    expected_away_goals: float
    outcome: OutcomeOut
    outcome_ci: dict[str, IntervalOut]
    most_likely_score: CorrectScoreOut
    top_scorelines: list[CorrectScoreOut]
    totals: list[TotalsOut]
    btts_yes: float
    btts_no: float
    total_goals_distribution: list[float]
    score_matrix: list[list[float]]
    models: list[ModelComparisonOut]
    factors: list[FactorOut]
    monte_carlo: MonteCarloOut
    home_win_prob_base: float
    confidence: float
    danger_players: list[DangerPlayerOut]
    narrative: list[str]


# -- Composite payloads ----------------------------------------------------
class ShotOut(BaseModel):
    x: float
    y: float
    xg: float
    team: str            # "home" | "away"


class MatchPage(BaseModel):
    fixture: FixtureOut
    home: TeamDetail
    away: TeamDetail
    home_position: int | None
    away_position: int | None
    prediction: PredictionOut
    head_to_head: list[PlayedMatchOut]
    home_recent: list[PlayedMatchOut]
    away_recent: list[PlayedMatchOut]
    shot_map: list[ShotOut]


class FixtureCard(BaseModel):
    fixture: FixtureOut
    outcome: OutcomeOut
    expected_home_goals: float
    expected_away_goals: float
    most_likely_score: CorrectScoreOut
    confidence: float
    btts_yes: float
    over_2_5: float


class TrendingTeam(BaseModel):
    team: TeamSummary
    league_name: str
    form: FormOut
    elo: float


class PlatformStats(BaseModel):
    leagues: int
    teams: int
    players: int
    matches_analyzed: int
    fixtures_upcoming: int
    monte_carlo_per_match: int
    models: int


class Overview(BaseModel):
    stats: PlatformStats
    featured: list[FixtureCard]
    top_predictions: list[FixtureCard]
    trending: list[TrendingTeam]
    recent_results: list[PlayedMatchOut]
