"""Monte Carlo match simulator.

Rather than resampling the analytic score matrix (which would only reproduce it),
we simulate with *parameter uncertainty*: each of the N virtual matches draws its
scoring rates from a Gamma distribution centred on the model's expected goals.
The Gamma-Poisson mixture is a Negative-Binomial marginal — it is overdispersed
relative to a plain Poisson, which honestly reflects that we do not know the true
λ exactly. The spread of the 100 000 simulated matches then yields Wilson
confidence intervals for every market.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from app.ml.results import CorrectScore, Interval, MonteCarloResult, Outcome1X2


def wilson_interval(successes: int, n: int, z: float = 1.96) -> Interval:
    """Wilson score interval for a binomial proportion (better than normal approx)."""
    if n == 0:
        return Interval(0.0, 0.0, 0.0)
    p = successes / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    margin = (z / denom) * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    return Interval(p, max(0.0, centre - margin), min(1.0, centre + margin))


@dataclass
class MonteCarloSimulator:
    n_sims: int = 100_000
    # Dispersion of the Gamma prior on λ. Higher shape => tighter (more certain).
    gamma_shape: float = 14.0
    seed: int = 7

    def simulate(self, lambda_home: float, lambda_away: float) -> MonteCarloResult:
        rng = np.random.default_rng(self.seed)
        k = self.gamma_shape
        # Gamma(shape=k, scale=lambda/k) has mean=lambda, CV=1/sqrt(k).
        lam_h = rng.gamma(shape=k, scale=max(lambda_home, 1e-4) / k, size=self.n_sims)
        lam_a = rng.gamma(shape=k, scale=max(lambda_away, 1e-4) / k, size=self.n_sims)
        goals_h = rng.poisson(lam_h)
        goals_a = rng.poisson(lam_a)

        n = self.n_sims
        home_wins = int(np.sum(goals_h > goals_a))
        draws = int(np.sum(goals_h == goals_a))
        away_wins = int(np.sum(goals_h < goals_a))
        btts = int(np.sum((goals_h > 0) & (goals_a > 0)))
        over25 = int(np.sum(goals_h + goals_a > 2))

        outcome = Outcome1X2(home_wins / n, draws / n, away_wins / n)
        outcome_ci = {
            "home": wilson_interval(home_wins, n),
            "draw": wilson_interval(draws, n),
            "away": wilson_interval(away_wins, n),
        }

        # Most common simulated scorelines.
        cap = 7
        gh = np.clip(goals_h, 0, cap)
        ga = np.clip(goals_a, 0, cap)
        pairs, counts = np.unique(np.stack([gh, ga], axis=1), axis=0, return_counts=True)
        order = np.argsort(counts)[::-1][:6]
        top = [
            CorrectScore(int(pairs[i][0]), int(pairs[i][1]), float(counts[i] / n))
            for i in order
        ]

        return MonteCarloResult(
            simulations=n,
            outcome=outcome,
            outcome_ci=outcome_ci,
            btts_yes=wilson_interval(btts, n),
            over_2_5=wilson_interval(over25, n),
            expected_home_goals=float(np.mean(goals_h)),
            expected_away_goals=float(np.mean(goals_a)),
            top_scorelines=top,
        )
