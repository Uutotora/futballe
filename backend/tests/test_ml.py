"""Correctness tests for the prediction engine and its models."""

from __future__ import annotations

import numpy as np
import pytest

from app.data.store import get_store
from app.ml.elo import EloModel
from app.ml.engine import PredictionEngine
from app.ml.monte_carlo import wilson_interval
from app.ml.poisson import DixonColesModel


@pytest.fixture(scope="module")
def store():
    return get_store()


@pytest.fixture(scope="module")
def engine(store):
    return PredictionEngine(store)


def test_universe_is_populated(store):
    assert len(store.leagues()) == 4
    assert len(store.all_teams()) == 64
    assert len(store.all_fixtures()) > 0
    total_matches = sum(len(store.league_history(lg.id)) for lg in store.leagues())
    assert total_matches > 900  # double round-robin across leagues


def test_score_distribution_normalised():
    dc = DixonColesModel()
    dist = dc.score_distribution(1.7, 1.1)
    assert dist.matrix.sum() == pytest.approx(1.0, abs=1e-9)
    h, d, a = dist.outcome_1x2()
    assert h + d + a == pytest.approx(1.0, abs=1e-6)
    over, under = dist.over_under(2.5)
    assert over + under == pytest.approx(1.0, abs=1e-6)
    yes, no = dist.btts()
    assert yes + no == pytest.approx(1.0, abs=1e-6)


def test_higher_lambda_means_more_goals():
    dc = DixonColesModel()
    weak = dc.score_distribution(0.7, 0.7).outcome_1x2()
    strong_home = dc.score_distribution(2.4, 0.7).outcome_1x2()
    assert strong_home[0] > weak[0]  # home much more likely to win


def test_elo_probabilities_sum_to_one():
    elo = EloModel()
    elo.ratings = {"a": 1700, "b": 1400}
    h, d, a = elo.predict_1x2("a", "b")
    assert h + d + a == pytest.approx(1.0, abs=1e-9)
    assert h > a  # stronger + home advantage => home favoured


def test_wilson_interval_brackets_point():
    iv = wilson_interval(5000, 10000)
    assert iv.low < iv.value < iv.high
    assert 0.0 <= iv.low and iv.high <= 1.0


def test_prediction_is_coherent(engine, store):
    fixture = store.all_fixtures()[0]
    r = engine.predict(fixture.id)

    # Probabilities are valid and normalised.
    s = r.outcome.home + r.outcome.draw + r.outcome.away
    assert s == pytest.approx(1.0, abs=1e-6)
    for p in (r.outcome.home, r.outcome.draw, r.outcome.away):
        assert 0.0 <= p <= 1.0

    # Headline 1X2 matches the score matrix it is derived from.
    m = np.array(r.score_matrix)
    assert float(np.tril(m, -1).sum()) == pytest.approx(r.outcome.home, abs=0.02)

    # Monte Carlo CI brackets the headline home probability.
    ci = r.monte_carlo.outcome_ci["home"]
    assert ci.low <= r.outcome.home <= ci.high or abs(ci.value - r.outcome.home) < 0.03
    assert r.monte_carlo.simulations == 100_000

    # Markets are internally consistent.
    assert r.btts_yes + r.btts_no == pytest.approx(1.0, abs=1e-6)
    for t in r.totals:
        assert t.over + t.under == pytest.approx(1.0, abs=1e-6)

    # Diagnostics present.
    assert r.expected_home_goals > 0 and r.expected_away_goals > 0
    assert 0.0 <= r.confidence <= 100.0
    assert any(mdl.name == "Stacking Ensemble" for mdl in r.models)
    assert len(r.factors) == 6
    assert len(r.danger_players) > 0
    assert len(r.narrative) >= 4


def test_prediction_is_deterministic(engine, store):
    fid = store.all_fixtures()[0].id
    r1 = engine.predict(fid)
    r2 = engine.predict(fid)
    assert r1.outcome.home == pytest.approx(r2.outcome.home)
    assert r1.most_likely_score.home_goals == r2.most_likely_score.home_goals
