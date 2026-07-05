"""ELO rating system for football.

A World-Football-ELO style implementation: goal-difference weighted K-factor,
home-field advantage as a rating bonus, and a standalone 1X2 model derived from
the expected score. The engine runs the whole match history chronologically to
obtain each team's current rating, which is one of the ensemble's base models.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from app.domain.entities import PlayedMatch


@dataclass
class EloConfig:
    base_rating: float = 1500.0
    k_factor: float = 22.0
    home_advantage: float = 70.0       # rating points added to the home side
    draw_peak: float = 0.28            # max draw probability (evenly matched)
    draw_spread: float = 0.42          # how quickly draw prob decays with imbalance


@dataclass
class EloModel:
    config: EloConfig = field(default_factory=EloConfig)
    ratings: dict[str, float] = field(default_factory=dict)

    def rating(self, team_id: str) -> float:
        return self.ratings.get(team_id, self.config.base_rating)

    @staticmethod
    def _goal_diff_multiplier(margin: int) -> float:
        """Larger wins move ratings more (diminishing returns)."""
        if margin <= 1:
            return 1.0
        if margin == 2:
            return 1.5
        if margin == 3:
            return 1.75
        return 1.75 + (margin - 3) / 8.0

    def _expected_home(self, home_id: str, away_id: str) -> float:
        diff = self.rating(home_id) + self.config.home_advantage - self.rating(away_id)
        return 1.0 / (1.0 + 10 ** (-diff / 400.0))

    def update(self, match: PlayedMatch) -> None:
        exp_home = self._expected_home(match.home_id, match.away_id)
        if match.home_goals > match.away_goals:
            score_home = 1.0
        elif match.home_goals < match.away_goals:
            score_home = 0.0
        else:
            score_home = 0.5
        margin = abs(match.home_goals - match.away_goals)
        k = self.config.k_factor * self._goal_diff_multiplier(margin)
        delta = k * (score_home - exp_home)
        self.ratings[match.home_id] = self.rating(match.home_id) + delta
        self.ratings[match.away_id] = self.rating(match.away_id) - delta

    def fit(self, matches: list[PlayedMatch]) -> "EloModel":
        for match in sorted(matches, key=lambda m: m.kickoff):
            self.update(match)
        return self

    def predict_1x2(self, home_id: str, away_id: str) -> tuple[float, float, float]:
        """Standalone win/draw/loss probabilities from the rating gap.

        The expected score ``e`` (0-1) fixes P(win) + 0.5 P(draw). We model the
        draw share as a Gaussian bump peaking when teams are evenly matched, then
        solve for a consistent (win, draw, loss) split.
        """
        e = self._expected_home(home_id, away_id)
        imbalance = 2.0 * e - 1.0
        p_draw = self.config.draw_peak * math.exp(-(imbalance**2) / (2 * self.config.draw_spread**2))
        p_home = e - 0.5 * p_draw
        p_away = 1.0 - p_draw - p_home
        # Clamp for numerical safety then renormalise.
        p_home = max(p_home, 1e-6)
        p_away = max(p_away, 1e-6)
        p_draw = max(p_draw, 1e-6)
        total = p_home + p_draw + p_away
        return p_home / total, p_draw / total, p_away / total
