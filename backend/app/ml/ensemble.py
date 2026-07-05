"""Stacking ensemble and model comparison.

The final 1X2 estimate blends the two base learners — the Poisson/Dixon-Coles
goal model and the ELO logistic model — with weights derived from how well each
actually predicts held-out history (log-loss). This is a lightweight stacking
meta-learner: better-calibrated base models earn more weight, so "compare models
and pick the best" is data-driven rather than hand-tuned.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

from app.domain.entities import PlayedMatch
from app.ml.results import ModelComparison, Outcome1X2

Predict1X2 = Callable[[str, str], tuple[float, float, float]]
_EPS = 1e-12


def log_loss_1x2(predict: Predict1X2, matches: list[PlayedMatch]) -> float:
    """Multiclass log-loss of a 1X2 model over played matches (lower = better)."""
    if not matches:
        return 1.0986  # log(3): uninformed baseline
    total = 0.0
    for m in matches:
        ph, pd, pa = predict(m.home_id, m.away_id)
        s = ph + pd + pa
        ph, pd, pa = ph / s, pd / s, pa / s
        if m.result == "H":
            p = ph
        elif m.result == "D":
            p = pd
        else:
            p = pa
        total += -math.log(max(p, _EPS))
    return total / len(matches)


@dataclass
class EnsembleModel:
    beta: float = 6.0            # sharpness of weight allocation from log-loss
    poisson_prior: float = 0.62  # tie-breaking prior weights (used with data weights)
    elo_prior: float = 0.38

    def _weights(self, losses: dict[str, float]) -> dict[str, float]:
        # Softmax over negative log-loss, anchored by priors for stability.
        best = min(losses.values())
        raw = {name: math.exp(-self.beta * (loss - best)) for name, loss in losses.items()}
        prior = {"poisson": self.poisson_prior, "elo": self.elo_prior}
        blended = {name: raw[name] * prior.get(name, 1.0) for name in raw}
        z = sum(blended.values())
        return {name: w / z for name, w in blended.items()}

    def combine(
        self,
        base_probs: dict[str, tuple[float, float, float]],
        losses: dict[str, float],
    ) -> tuple[Outcome1X2, list[ModelComparison]]:
        weights = self._weights(losses)
        home = sum(weights[n] * base_probs[n][0] for n in base_probs)
        draw = sum(weights[n] * base_probs[n][1] for n in base_probs)
        away = sum(weights[n] * base_probs[n][2] for n in base_probs)
        s = home + draw + away
        final = Outcome1X2(home / s, draw / s, away / s)

        pretty = {"poisson": "Poisson · Dixon-Coles", "elo": "ELO Logistic"}
        comparison = [
            ModelComparison(
                name=pretty.get(n, n),
                home=base_probs[n][0],
                draw=base_probs[n][1],
                away=base_probs[n][2],
                log_loss_cv=losses[n],
                weight=weights[n],
            )
            for n in base_probs
        ]
        # Include the ensemble itself for transparency (its blended log-loss is
        # computed by the engine and injected as the "ensemble" key if present).
        comparison.sort(key=lambda c: c.log_loss_cv)
        return final, comparison
