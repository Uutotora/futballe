"""ML / statistical prediction engine.

Public entry point is :class:`app.ml.engine.PredictionEngine`. The individual
models (ELO, attack/defense strengths, Poisson + Dixon-Coles, Monte Carlo,
ensemble, explainability) are composed there.
"""

from app.ml.engine import PredictionEngine

__all__ = ["PredictionEngine"]
