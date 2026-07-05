"""Poisson goal model with the Dixon-Coles low-score correction.

The joint distribution of (home goals, away goals) is modelled as two Poisson
variables with means ``lambda_home`` / ``lambda_away``, coupled by the
Dixon-Coles ``tau`` adjustment that fixes the well-known underestimation of
0-0, 1-0, 0-1 and 1-1 scorelines in the naive independent model.

From the resulting score matrix we derive every market the product exposes:
1X2, totals (over/under), both-teams-to-score, correct scores and the total
goals distribution.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

MAX_GOALS = 12


def poisson_pmf_vector(lam: float, k_max: int) -> np.ndarray:
    """P(X = k) for k = 0..k_max for a Poisson(lam), computed stably."""
    k = np.arange(0, k_max + 1)
    log_pmf = -lam + k * np.log(lam) - _log_factorial(k)
    return np.exp(log_pmf)


def _log_factorial(k: np.ndarray) -> np.ndarray:
    # lgamma(k+1) = log(k!)
    from math import lgamma

    return np.array([lgamma(int(x) + 1) for x in k], dtype=float)


def _dc_tau(i: int, j: int, lam_h: float, lam_a: float, rho: float) -> float:
    """Dixon-Coles dependency adjustment for the four lowest scorelines."""
    if i == 0 and j == 0:
        return 1.0 - lam_h * lam_a * rho
    if i == 0 and j == 1:
        return 1.0 + lam_h * rho
    if i == 1 and j == 0:
        return 1.0 + lam_a * rho
    if i == 1 and j == 1:
        return 1.0 - rho
    return 1.0


@dataclass
class ScoreDistribution:
    matrix: np.ndarray            # (MAX_GOALS+1, MAX_GOALS+1), P(home=i, away=j)
    lambda_home: float
    lambda_away: float

    # -- Markets -----------------------------------------------------------
    def outcome_1x2(self) -> tuple[float, float, float]:
        home = float(np.tril(self.matrix, -1).sum())   # i > j
        draw = float(np.trace(self.matrix))            # i == j
        away = float(np.triu(self.matrix, 1).sum())    # i < j
        return home, draw, away

    def over_under(self, line: float) -> tuple[float, float]:
        idx = np.add.outer(np.arange(self.matrix.shape[0]), np.arange(self.matrix.shape[1]))
        over = float(self.matrix[idx > line].sum())
        under = float(self.matrix[idx < line].sum())
        return over, under

    def btts(self) -> tuple[float, float]:
        yes = float(self.matrix[1:, 1:].sum())
        return yes, 1.0 - yes

    def total_goals_distribution(self, k_max: int = 8) -> list[float]:
        idx = np.add.outer(np.arange(self.matrix.shape[0]), np.arange(self.matrix.shape[1]))
        dist = [float(self.matrix[idx == k].sum()) for k in range(k_max + 1)]
        return dist

    def top_scorelines(self, n: int = 8) -> list[tuple[int, int, float]]:
        flat = [(i, j, float(self.matrix[i, j]))
                for i in range(self.matrix.shape[0])
                for j in range(self.matrix.shape[1])]
        flat.sort(key=lambda t: t[2], reverse=True)
        return flat[:n]

    def most_likely_score(self) -> tuple[int, int, float]:
        return self.top_scorelines(1)[0]


@dataclass
class DixonColesModel:
    rho: float = -0.06            # negative -> boosts draws / low scores
    max_goals: int = MAX_GOALS

    def score_distribution(self, lambda_home: float, lambda_away: float) -> ScoreDistribution:
        lambda_home = max(lambda_home, 1e-4)
        lambda_away = max(lambda_away, 1e-4)
        ph = poisson_pmf_vector(lambda_home, self.max_goals)
        pa = poisson_pmf_vector(lambda_away, self.max_goals)
        matrix = np.outer(ph, pa)
        # Apply Dixon-Coles tau to the four low-score cells.
        for i in (0, 1):
            for j in (0, 1):
                matrix[i, j] *= _dc_tau(i, j, lambda_home, lambda_away, self.rho)
        matrix /= matrix.sum()
        return ScoreDistribution(matrix=matrix, lambda_home=lambda_home, lambda_away=lambda_away)
