"""Prediction explainability.

We attribute the final prediction to its contextual drivers with a leave-one-out
analysis: recompute the 1X2 outcome with each factor neutralised (multiplier set
to 1.0) and measure how much P(home win) shifts. The signed shift is that
factor's contribution — this is what turns "the model says 58%" into "home field
+4.1pts, form +2.3pts, missing striker −3.0pts".
"""

from __future__ import annotations

from app.ml.features import FeatureEffect
from app.ml.poisson import DixonColesModel
from app.ml.results import FactorContribution


def attribute_factors(
    model: DixonColesModel,
    base_lambda_home: float,
    base_lambda_away: float,
    effects: list[FeatureEffect],
) -> list[FactorContribution]:
    # Fully adjusted lambdas (all factors applied).
    full_h = base_lambda_home
    full_a = base_lambda_away
    for e in effects:
        full_h *= e.home_mult
        full_a *= e.away_mult
    p_home_full = model.score_distribution(full_h, full_a).outcome_1x2()[0]

    contributions: list[FactorContribution] = []
    for target in effects:
        # Counterfactual: apply every factor except `target`.
        cf_h = base_lambda_home
        cf_a = base_lambda_away
        for e in effects:
            if e.name == target.name:
                continue
            cf_h *= e.home_mult
            cf_a *= e.away_mult
        p_home_cf = model.score_distribution(cf_h, cf_a).outcome_1x2()[0]
        delta = (p_home_full - p_home_cf) * 100.0  # percentage points
        contributions.append(
            FactorContribution(
                name=target.name,
                label=target.label,
                delta_home_win=round(delta, 2),
                home_multiplier=round(target.home_mult, 3),
                away_multiplier=round(target.away_mult, 3),
                note=target.note,
            )
        )
    contributions.sort(key=lambda c: abs(c.delta_home_win), reverse=True)
    return contributions
