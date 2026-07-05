"""Result value objects produced by the prediction engine.

These are framework-free dataclasses; the API layer maps them to Pydantic
schemas. Keeping them separate means the engine can be used from a notebook,
a Celery worker or a CLI without importing FastAPI.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Interval:
    """A probability point estimate with a confidence interval."""

    value: float
    low: float
    high: float

    @staticmethod
    def point(value: float) -> "Interval":
        return Interval(value, value, value)


@dataclass(frozen=True)
class Outcome1X2:
    home: float
    draw: float
    away: float

    def as_dict(self) -> dict[str, float]:
        return {"home": self.home, "draw": self.draw, "away": self.away}


@dataclass(frozen=True)
class TotalsMarket:
    line: float
    over: float
    under: float


@dataclass(frozen=True)
class CorrectScore:
    home_goals: int
    away_goals: int
    probability: float


@dataclass(frozen=True)
class ModelComparison:
    name: str
    home: float
    draw: float
    away: float
    log_loss_cv: float           # cross-validated log-loss (lower = better)
    weight: float                # weight in the final ensemble


@dataclass(frozen=True)
class FactorContribution:
    """How a single contextual factor moved the prediction."""

    name: str
    label: str                   # human-readable
    delta_home_win: float        # signed change in P(home win), pct points
    home_multiplier: float       # applied multiplier on home xG
    away_multiplier: float       # applied multiplier on away xG
    note: str


@dataclass(frozen=True)
class DangerPlayer:
    id: str
    name: str
    team_id: str
    position: str
    threat: float                # composite 0-100 threat index
    xgi_per_90: float
    goals: int
    assists: int
    rating: float


@dataclass(frozen=True)
class MonteCarloResult:
    simulations: int
    outcome: Outcome1X2
    outcome_ci: dict[str, Interval]
    btts_yes: Interval
    over_2_5: Interval
    expected_home_goals: float
    expected_away_goals: float
    # (home_goals, away_goals) -> probability for the most common simulated scores
    top_scorelines: list[CorrectScore] = field(default_factory=list)


@dataclass(frozen=True)
class PredictionResult:
    fixture_id: str
    generated_at: str
    # Expected goals (model lambdas after all adjustments)
    expected_home_goals: float
    expected_away_goals: float
    # Final ensemble markets
    outcome: Outcome1X2
    outcome_ci: dict[str, Interval]
    most_likely_score: CorrectScore
    top_scorelines: list[CorrectScore]
    totals: list[TotalsMarket]
    btts_yes: float
    btts_no: float
    total_goals_distribution: list[float]     # P(total = k) for k = 0..len-1
    score_matrix: list[list[float]]           # P(home=i, away=j)
    # Diagnostics / explainability
    models: list[ModelComparison]
    factors: list[FactorContribution]
    monte_carlo: MonteCarloResult
    home_win_prob_base: float                 # before contextual factors
    confidence: float                         # 0-100 model agreement / decisiveness
    danger_players: list[DangerPlayer]
    narrative: list[str]                      # AI-style explanation, sentence per bullet
