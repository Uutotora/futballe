"""Prediction engine — composition root for the whole ML stack.

Given a fixture it fits (and caches) the per-league ELO and attack/defence
models, derives base expected goals, layers the contextual feature adjustments,
builds the Dixon-Coles score distribution, blends base learners into a stacking
ensemble, validates with a 100k Monte Carlo run, attributes the result to its
drivers and writes a natural-language explanation.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol

from app.core.config import get_settings
from app.domain.entities import Fixture, PlayedMatch, Team
from app.domain.enums import Position
from app.ml.elo import EloModel
from app.ml.ensemble import EnsembleModel, log_loss_1x2
from app.ml.explain import attribute_factors
from app.ml.features import (
    FeatureEffect,
    FormSummary,
    absence_effect,
    fatigue_effect,
    form_effect,
    home_advantage_effect,
    motivation_effect,
    summarise_form,
    weather_effect,
)
from app.ml.monte_carlo import MonteCarloSimulator
from app.ml.poisson import DixonColesModel
from app.ml.results import (
    CorrectScore,
    DangerPlayer,
    ModelComparison,
    Outcome1X2,
    PredictionResult,
    TotalsMarket,
)
from app.ml.strength import LeagueStrength, StrengthModel


class MatchDataSource(Protocol):
    def get_fixture(self, fixture_id: str) -> Fixture: ...
    def get_team(self, team_id: str) -> Team: ...
    def league_history(self, league_id: str) -> list[PlayedMatch]: ...
    def team_recent(self, team_id: str, n: int) -> list[PlayedMatch]: ...


@dataclass
class _LeagueModels:
    elo: EloModel
    strength: LeagueStrength
    losses: dict[str, float]      # per-model log-loss on recent history (cached)
    ens_loss: float              # ensemble log-loss (cached)


class PredictionEngine:
    def __init__(self, source: MatchDataSource) -> None:
        self.source = source
        self.settings = get_settings()
        self.dc = DixonColesModel()
        self.ensemble = EnsembleModel(
            poisson_prior=self.settings.ensemble_poisson_weight,
            elo_prior=self.settings.ensemble_elo_weight,
        )
        self._cache: dict[str, _LeagueModels] = {}

    # -- Model fitting (cached per league) ---------------------------------
    def _models(self, league_id: str) -> _LeagueModels:
        if league_id not in self._cache:
            history = self.source.league_history(league_id)
            elo = EloModel().fit(history)
            strength = StrengthModel().fit(history)
            recent = sorted(history, key=lambda m: m.kickoff)[-160:]

            def poisson_predict(h_id: str, a_id: str) -> tuple[float, float, float]:
                lh, la = strength.base_lambdas(h_id, a_id)
                return self.dc.score_distribution(lh, la).outcome_1x2()

            losses = {
                "poisson": log_loss_1x2(poisson_predict, recent),
                "elo": log_loss_1x2(elo.predict_1x2, recent),
            }
            wp = self.settings.ensemble_poisson_weight
            we = self.settings.ensemble_elo_weight

            def ensemble_predict(h_id: str, a_id: str) -> tuple[float, float, float]:
                p = poisson_predict(h_id, a_id)
                e = elo.predict_1x2(h_id, a_id)
                blended = (wp * p[0] + we * e[0], wp * p[1] + we * e[1], wp * p[2] + we * e[2])
                s = sum(blended)
                return blended[0] / s, blended[1] / s, blended[2] / s

            ens_loss = log_loss_1x2(ensemble_predict, recent)
            self._cache[league_id] = _LeagueModels(
                elo=elo, strength=strength, losses=losses, ens_loss=ens_loss
            )
        return self._cache[league_id]

    def elo_rating(self, league_id: str, team_id: str) -> float:
        return self._models(league_id).elo.rating(team_id)

    # -- Prediction --------------------------------------------------------
    def predict(self, fixture_id: str) -> PredictionResult:
        fixture = self.source.get_fixture(fixture_id)
        home = self.source.get_team(fixture.home_id)
        away = self.source.get_team(fixture.away_id)
        models = self._models(fixture.league_id)

        base_h, base_a = models.strength.base_lambdas(home.id, away.id)

        # Contextual features.
        home_form = summarise_form(home.id, self.source.team_recent(home.id, 8))
        away_form = summarise_form(away.id, self.source.team_recent(away.id, 8))
        effects: list[FeatureEffect] = [
            home_advantage_effect(fixture, home),
            form_effect(home_form, away_form),
            fatigue_effect(fixture),
            absence_effect(home, away),
            weather_effect(fixture),
            motivation_effect(fixture),
        ]

        goal_h, goal_a = base_h, base_a       # goal-model lambdas after context
        for e in effects:
            goal_h *= e.home_mult
            goal_a *= e.away_mult

        base_dist = self.dc.score_distribution(base_h, base_a)

        # Base learners (on the contextual goal model vs pure ELO).
        poisson_1x2 = self.dc.score_distribution(goal_h, goal_a).outcome_1x2()
        elo_1x2 = models.elo.predict_1x2(home.id, away.id)

        # Model comparison with data-driven weights (log-losses cached per league).
        base_probs = {"poisson": poisson_1x2, "elo": elo_1x2}
        target, comparison = self.ensemble.combine(base_probs, models.losses)

        # Reconcile lambdas to the ensemble view: keep the goal model's expected
        # total but tilt the supremacy so the score matrix, totals, BTTS, Monte
        # Carlo and the headline 1X2 are all derived from ONE coherent (λH, λA).
        total = goal_h + goal_a
        final_h, final_a = self._reconcile(total, target.home, target.away)
        dist = self.dc.score_distribution(final_h, final_a)
        outcome = Outcome1X2(*dist.outcome_1x2())
        comparison = self._append_ensemble_row(comparison, outcome, models.ens_loss)

        # Monte Carlo validation + confidence intervals (same reconciled lambdas).
        mc = MonteCarloSimulator(n_sims=self.settings.monte_carlo_sims).simulate(final_h, final_a)
        outcome_ci = mc.outcome_ci

        # Markets.
        totals = []
        for line in (1.5, 2.5, 3.5):
            over, under = dist.over_under(line)
            totals.append(TotalsMarket(line=line, over=over, under=under))
        btts_yes, btts_no = dist.btts()
        mls = dist.most_likely_score()
        tops = [CorrectScore(i, j, p) for i, j, p in dist.top_scorelines(8)]
        total_dist = dist.total_goals_distribution(8)
        matrix7 = dist.matrix[:7, :7].tolist()

        # Explainability + confidence.
        factors = attribute_factors(self.dc, base_h, base_a, effects)
        confidence = self._confidence(outcome, poisson_1x2, elo_1x2)
        danger = self._danger_players(home, away)
        narrative = self._narrative(
            home, away, fixture, outcome, dist, home_form, away_form, factors, btts_yes
        )

        return PredictionResult(
            fixture_id=fixture_id,
            generated_at=datetime.now(timezone.utc).isoformat(),
            expected_home_goals=round(dist.lambda_home, 3),
            expected_away_goals=round(dist.lambda_away, 3),
            outcome=outcome,
            outcome_ci=outcome_ci,
            most_likely_score=CorrectScore(mls[0], mls[1], mls[2]),
            top_scorelines=tops,
            totals=totals,
            btts_yes=btts_yes,
            btts_no=btts_no,
            total_goals_distribution=total_dist,
            score_matrix=matrix7,
            models=comparison,
            factors=factors,
            monte_carlo=mc,
            home_win_prob_base=base_dist.outcome_1x2()[0],
            confidence=confidence,
            danger_players=danger,
            narrative=narrative,
        )

    # -- Helpers -----------------------------------------------------------
    def _reconcile(self, total: float, target_home: float, target_away: float,
                   iters: int = 44) -> tuple[float, float]:
        """Find (λH, λA) with λH+λA == total whose Dixon-Coles win/loss gap
        matches the ensemble's target. P(home)-P(away) is monotone in supremacy,
        so a bisection converges quickly and keeps every market coherent."""
        target_diff = target_home - target_away
        lo, hi = -total * 0.985, total * 0.985
        mid = 0.0
        for _ in range(iters):
            mid = (lo + hi) / 2
            lh = max((total + mid) / 2, 1e-3)
            la = max((total - mid) / 2, 1e-3)
            h, _d, a = self.dc.score_distribution(lh, la).outcome_1x2()
            if (h - a) < target_diff:
                lo = mid
            else:
                hi = mid
        return max((total + mid) / 2, 1e-3), max((total - mid) / 2, 1e-3)

    @staticmethod
    def _append_ensemble_row(
        comparison: list[ModelComparison],
        outcome: Outcome1X2,
        ens_loss: float,
    ) -> list[ModelComparison]:
        row = ModelComparison(
            name="Stacking Ensemble",
            home=outcome.home,
            draw=outcome.draw,
            away=outcome.away,
            log_loss_cv=ens_loss,
            weight=1.0,
        )
        out = comparison + [row]
        out.sort(key=lambda c: c.log_loss_cv)
        return out

    @staticmethod
    def _confidence(final: Outcome1X2, poisson: tuple, elo: tuple) -> float:
        probs = [final.home, final.draw, final.away]
        decisiveness = (max(probs) - 1 / 3) / (1 - 1 / 3)
        tv = 0.5 * sum(abs(a - b) for a, b in zip(poisson, elo))  # total variation
        agreement = 1.0 - tv
        conf = 100.0 * (0.6 * max(decisiveness, 0.0) + 0.4 * max(agreement, 0.0))
        return round(min(max(conf, 0.0), 100.0), 1)

    @staticmethod
    def _danger_players(home: Team, away: Team, top_n: int = 6) -> list[DangerPlayer]:
        candidates: list[DangerPlayer] = []
        for team in (home, away):
            for p in team.available_players:
                if p.position not in (Position.FORWARD, Position.MIDFIELDER):
                    continue
                threat = 100.0 * (
                    0.55 * min(p.xgi_per_90 / 0.9, 1.6)
                    + 0.30 * max(min((p.rating - 6.0) / 2.0, 1.0), 0.0)
                    + 0.15 * min(p.goals / 16.0, 1.0)
                )
                candidates.append(
                    DangerPlayer(
                        id=p.id,
                        name=p.name,
                        team_id=team.id,
                        position=p.position.value,
                        threat=round(min(threat, 100.0), 1),
                        xgi_per_90=round(p.xgi_per_90, 2),
                        goals=p.goals,
                        assists=p.assists,
                        rating=round(p.rating, 2),
                    )
                )
        candidates.sort(key=lambda d: d.threat, reverse=True)
        return candidates[:top_n]

    @staticmethod
    def _narrative(
        home: Team,
        away: Team,
        fixture: Fixture,
        outcome: Outcome1X2,
        dist,
        home_form: FormSummary,
        away_form: FormSummary,
        factors: list,
        btts_yes: float,
    ) -> list[str]:
        probs = {"home": outcome.home, "draw": outcome.draw, "away": outcome.away}
        fav_key = max(probs, key=probs.get)
        fav_name = {"home": home.name, "draw": "ничья", "away": away.name}[fav_key]
        fav_prob = probs[fav_key] * 100
        mls = dist.most_likely_score()

        bullets = []
        if fav_key == "draw":
            bullets.append(
                f"Модель не выделяет фаворита: наиболее вероятный исход — ничья ({fav_prob:.0f}%). "
                f"Победы {home.name} и {away.name} оцениваются в {outcome.home*100:.0f}% и {outcome.away*100:.0f}%."
            )
        else:
            bullets.append(
                f"Небольшое преимущество у {fav_name} — вероятность {fav_prob:.0f}% "
                f"(П1 {outcome.home*100:.0f}% · X {outcome.draw*100:.0f}% · П2 {outcome.away*100:.0f}%)."
            )
        bullets.append(
            f"Ожидаемые голы: {dist.lambda_home:.2f} × {dist.lambda_away:.2f}. "
            f"Наиболее вероятный счёт — {mls[0]}:{mls[1]} ({mls[2]*100:.0f}%)."
        )
        top2 = [f for f in factors if abs(f.delta_home_win) >= 0.5][:2]
        if top2:
            phrasing = "; ".join(
                f"{f.label.lower()} {'+' if f.delta_home_win >= 0 else '−'}{abs(f.delta_home_win):.1f} п.п."
                for f in top2
            )
            bullets.append(f"Ключевые факторы за/против хозяев: {phrasing}.")
        lean = "обе забьют" if btts_yes >= 0.5 else "не факт, что обе забьют"
        bullets.append(
            f"Тотал больше 2.5 — {dist.over_under(2.5)[0]*100:.0f}%, {lean} ({btts_yes*100:.0f}%)."
        )
        bullets.append(
            "Это вероятностная оценка с доверительными интервалами, а не гарантия исхода — "
            "футбол остаётся стохастическим."
        )
        return bullets
