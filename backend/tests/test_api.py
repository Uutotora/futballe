"""API contract tests via FastAPI TestClient."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_leagues(client):
    r = client.get("/api/leagues")
    assert r.status_code == 200
    leagues = r.json()
    assert len(leagues) == 4
    assert {"id", "name", "country", "team_count"} <= leagues[0].keys()


def test_overview(client):
    r = client.get("/api/overview")
    assert r.status_code == 200
    data = r.json()
    assert data["stats"]["monte_carlo_per_match"] == 100_000
    assert len(data["featured"]) > 0
    assert len(data["top_predictions"]) > 0
    assert len(data["trending"]) > 0


def test_fixtures_and_match_page(client):
    fixtures = client.get("/api/fixtures").json()
    assert len(fixtures) > 0
    fid = fixtures[0]["fixture"]["id"]

    r = client.get(f"/api/matches/{fid}")
    assert r.status_code == 200
    page = r.json()
    assert page["prediction"]["fixture_id"] == fid
    assert len(page["home"]["players"]) > 0
    assert len(page["shot_map"]) > 0
    outcome = page["prediction"]["outcome"]
    assert outcome["home"] + outcome["draw"] + outcome["away"] == pytest.approx(1.0, abs=1e-3)


def test_standings(client):
    lid = client.get("/api/leagues").json()[0]["id"]
    rows = client.get(f"/api/leagues/{lid}/standings").json()
    assert len(rows) == 16
    assert rows[0]["position"] == 1
    # Table is sorted by points descending.
    points = [r["points"] for r in rows]
    assert points == sorted(points, reverse=True)


def test_not_found(client):
    assert client.get("/api/matches/does-not-exist").status_code == 404
    assert client.get("/api/leagues/nope/standings").status_code == 404
