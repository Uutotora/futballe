"""Core domain entities.

Plain dataclasses with no dependency on the web framework, the ML stack or the
persistence layer. Everything above (application/ML/API) depends inward on this
module, never the other way round (Dependency Rule / Clean Architecture).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from app.domain.enums import MatchImportance, Position, WeatherType


@dataclass(frozen=True)
class Venue:
    name: str
    city: str
    capacity: int
    latitude: float = 0.0
    longitude: float = 0.0


@dataclass(frozen=True)
class WeatherConditions:
    type: WeatherType
    temperature_c: float
    wind_kph: float
    humidity: float
    precipitation_mm: float = 0.0


@dataclass
class Player:
    id: str
    name: str
    position: Position
    age: int
    market_value_m: float          # market value, € millions
    rating: float                  # 0-10 season rating
    minutes: int                   # minutes played this season
    goals: int
    assists: int
    xg: float                      # expected goals accumulated
    xa: float                      # expected assists accumulated
    shots: int
    key_passes: int
    available: bool = True         # False -> injured / suspended
    unavailable_reason: str | None = None

    @property
    def goals_per_90(self) -> float:
        return self.goals / self.minutes * 90 if self.minutes else 0.0

    @property
    def xgi_per_90(self) -> float:
        """Expected goal involvement (xG + xA) per 90 — the core threat metric."""
        return (self.xg + self.xa) / self.minutes * 90 if self.minutes else 0.0


@dataclass
class Team:
    id: str
    name: str
    short_name: str
    league_id: str
    venue: Venue
    primary_color: str
    secondary_color: str
    founded: int
    # Squad economics
    squad_value_m: float
    avg_age: float
    # Latent strength parameters (ground truth for the generator; estimated by
    # the ML layer from match history in production).
    attack_strength: float          # relative attacking quality (~1.0 = league avg)
    defense_strength: float         # relative defensive quality (~1.0 = league avg)
    home_advantage: float           # team-specific home multiplier
    players: list[Player] = field(default_factory=list)

    @property
    def available_players(self) -> list[Player]:
        return [p for p in self.players if p.available]

    @property
    def key_absences(self) -> list[Player]:
        return [p for p in self.players if not p.available]


@dataclass(frozen=True)
class MatchStats:
    """Full box score for one side of a played match."""

    goals: int
    xg: float
    shots: int
    shots_on_target: int
    possession: float               # 0-100
    pass_accuracy: float            # 0-100
    passes: int
    corners: int
    fouls: int
    yellow_cards: int
    red_cards: int
    offsides: int
    saves: int
    tackles: int
    interceptions: int
    # Shot map: list of (x, y in 0-100 attacking-thirds coords, xg, is_goal)
    shot_map: tuple[tuple[float, float, float, bool], ...] = ()


@dataclass
class PlayedMatch:
    """A finished match with a full result and box score for both teams."""

    id: str
    league_id: str
    season: str
    matchday: int
    kickoff: datetime
    home_id: str
    away_id: str
    home_stats: MatchStats
    away_stats: MatchStats

    @property
    def home_goals(self) -> int:
        return self.home_stats.goals

    @property
    def away_goals(self) -> int:
        return self.away_stats.goals

    @property
    def result(self) -> str:
        if self.home_goals > self.away_goals:
            return "H"
        if self.home_goals < self.away_goals:
            return "A"
        return "D"

    @property
    def total_goals(self) -> int:
        return self.home_goals + self.away_goals


@dataclass
class Fixture:
    """An upcoming (not yet played) match — the subject of a prediction."""

    id: str
    league_id: str
    season: str
    matchday: int
    kickoff: datetime
    home_id: str
    away_id: str
    venue: Venue
    weather: WeatherConditions
    referee: str
    importance: MatchImportance
    # Rest days since each team's previous fixture (fatigue / congestion signal).
    home_rest_days: int
    away_rest_days: int
    # Matches played in the last 14 days — schedule congestion.
    home_matches_14d: int
    away_matches_14d: int
    status: str = "scheduled"       # scheduled | live | finished


@dataclass
class League:
    id: str
    name: str
    country: str
    tier: int
    logo_hint: str
    season: str
    team_ids: list[str] = field(default_factory=list)
