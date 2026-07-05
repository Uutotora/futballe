"""Attack / defence strength estimation (Maher / Dixon-Coles style).

For every team we estimate four multiplicative coefficients relative to the
league average — attacking and defensive quality, split by home and away — from
its match history. Goals are blended with expected goals (xG), which is a more
stable and predictive signal than raw goals, and matches are recency-weighted
with an exponential half-life so current form is reflected in the ratings.

For a fixture (home ``H`` vs away ``A``)::

    lambda_home = mu_home * attack_home[H] * defence_away[A]
    lambda_away = mu_away * attack_away[A] * defence_home[H]

where ``mu_home`` / ``mu_away`` are league-average home / away goals.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from app.domain.entities import PlayedMatch


@dataclass
class StrengthConfig:
    xg_blend: float = 0.6           # weight on xG vs actual goals (0..1)
    half_life_matches: float = 8.0  # recency half-life
    prior_matches: float = 4.0      # shrinkage toward league mean (pseudo-count)
    floor: float = 0.35             # clamp coefficients to a sane band
    ceil: float = 2.6


@dataclass
class LeagueStrength:
    mu_home: float
    mu_away: float
    attack_home: dict[str, float]
    attack_away: dict[str, float]
    defence_home: dict[str, float]
    defence_away: dict[str, float]

    def base_lambdas(self, home_id: str, away_id: str) -> tuple[float, float]:
        lam_home = self.mu_home * self.attack_home.get(home_id, 1.0) * self.defence_away.get(away_id, 1.0)
        lam_away = self.mu_away * self.attack_away.get(away_id, 1.0) * self.defence_home.get(home_id, 1.0)
        return lam_home, lam_away


@dataclass
class StrengthModel:
    config: StrengthConfig = field(default_factory=StrengthConfig)

    def _blend(self, goals: float, xg: float) -> float:
        b = self.config.xg_blend
        return b * xg + (1.0 - b) * goals

    def fit(self, matches: list[PlayedMatch]) -> LeagueStrength:
        cfg = self.config
        ordered = sorted(matches, key=lambda m: m.kickoff)
        n = len(ordered)
        if n == 0:
            return LeagueStrength(1.4, 1.15, {}, {}, {}, {})

        # Exponential recency weights: newest match weight ~1, decaying backwards.
        decay = 0.5 ** (1.0 / cfg.half_life_matches)
        weights = [decay ** (n - 1 - i) for i in range(n)]

        # League-average home/away "effective goals" (xG-blended).
        wsum = sum(weights)
        mu_home = sum(w * self._blend(m.home_goals, m.home_stats.xg) for w, m in zip(weights, ordered)) / wsum
        mu_away = sum(w * self._blend(m.away_goals, m.away_stats.xg) for w, m in zip(weights, ordered)) / wsum
        mu_home = max(mu_home, 0.5)
        mu_away = max(mu_away, 0.4)

        # Weighted for/against accumulators per team and venue.
        acc: dict[str, dict[str, float]] = {}

        def bucket(team_id: str) -> dict[str, float]:
            return acc.setdefault(
                team_id,
                {"ha_for": 0.0, "ha_ag": 0.0, "hw": 0.0, "aa_for": 0.0, "aa_ag": 0.0, "aw": 0.0},
            )

        for w, m in zip(weights, ordered):
            h = bucket(m.home_id)
            a = bucket(m.away_id)
            h["ha_for"] += w * self._blend(m.home_goals, m.home_stats.xg)
            h["ha_ag"] += w * self._blend(m.away_goals, m.away_stats.xg)
            h["hw"] += w
            a["aa_for"] += w * self._blend(m.away_goals, m.away_stats.xg)
            a["aa_ag"] += w * self._blend(m.home_goals, m.home_stats.xg)
            a["aw"] += w

        prior = cfg.prior_matches

        def shrink(rate_num: float, rate_den: float, league_mean: float) -> float:
            """Bayesian shrinkage of a rate toward 1.0 (league average)."""
            if rate_den <= 0:
                return 1.0
            observed = (rate_num / rate_den) / league_mean
            # Blend observed ratio with prior of 1.0, weighted by sample size.
            coef = (rate_den * observed + prior * 1.0) / (rate_den + prior)
            return min(max(coef, cfg.floor), cfg.ceil)

        attack_home, attack_away, defence_home, defence_away = {}, {}, {}, {}
        for team_id, b in acc.items():
            attack_home[team_id] = shrink(b["ha_for"], b["hw"], mu_home)
            defence_home[team_id] = shrink(b["ha_ag"], b["hw"], mu_away)
            attack_away[team_id] = shrink(b["aa_for"], b["aw"], mu_away)
            defence_away[team_id] = shrink(b["aa_ag"], b["aw"], mu_home)

        return LeagueStrength(mu_home, mu_away, attack_home, attack_away, defence_home, defence_away)
