"""In-memory repository over the generated universe.

Implements the engine's ``MatchDataSource`` protocol and adds read queries the
API needs (standings, head-to-head, form, fixtures). A single cached instance is
shared across requests; in production this class would be backed by PostgreSQL.
"""

from __future__ import annotations

from functools import lru_cache

from app.core.config import get_settings
from app.data.generator import Universe, generate_universe
from app.domain.entities import Fixture, League, PlayedMatch, Team


class DataStore:
    def __init__(self, universe: Universe) -> None:
        self._u = universe
        # Indices for fast lookups.
        self._matches_by_league: dict[str, list[PlayedMatch]] = {}
        self._matches_by_team: dict[str, list[PlayedMatch]] = {}
        for m in universe.matches:
            self._matches_by_league.setdefault(m.league_id, []).append(m)
            self._matches_by_team.setdefault(m.home_id, []).append(m)
            self._matches_by_team.setdefault(m.away_id, []).append(m)
        for lst in self._matches_by_team.values():
            lst.sort(key=lambda m: m.kickoff)

    # -- MatchDataSource protocol -----------------------------------------
    def get_fixture(self, fixture_id: str) -> Fixture:
        return self._u.fixtures[fixture_id]

    def get_team(self, team_id: str) -> Team:
        return self._u.teams[team_id]

    def league_history(self, league_id: str) -> list[PlayedMatch]:
        return self._matches_by_league.get(league_id, [])

    def team_recent(self, team_id: str, n: int) -> list[PlayedMatch]:
        return self._matches_by_team.get(team_id, [])[-n:]

    # -- Query API ---------------------------------------------------------
    def leagues(self) -> list[League]:
        return list(self._u.leagues.values())

    def league(self, league_id: str) -> League | None:
        return self._u.leagues.get(league_id)

    def teams_in_league(self, league_id: str) -> list[Team]:
        lg = self._u.leagues.get(league_id)
        if not lg:
            return []
        return [self._u.teams[tid] for tid in lg.team_ids]

    def all_teams(self) -> list[Team]:
        return list(self._u.teams.values())

    def team(self, team_id: str) -> Team | None:
        return self._u.teams.get(team_id)

    def all_fixtures(self) -> list[Fixture]:
        return sorted(self._u.fixtures.values(), key=lambda f: f.kickoff)

    def fixtures_for_league(self, league_id: str) -> list[Fixture]:
        return [f for f in self.all_fixtures() if f.league_id == league_id]

    def fixture(self, fixture_id: str) -> Fixture | None:
        return self._u.fixtures.get(fixture_id)

    def team_matches(self, team_id: str) -> list[PlayedMatch]:
        return self._matches_by_team.get(team_id, [])

    def head_to_head(self, team_a: str, team_b: str, limit: int = 10) -> list[PlayedMatch]:
        pair = {team_a, team_b}
        matches = [m for m in self._matches_by_team.get(team_a, [])
                   if {m.home_id, m.away_id} == pair]
        matches.sort(key=lambda m: m.kickoff, reverse=True)
        return matches[:limit]

    def standings(self, league_id: str) -> list[dict]:
        teams = {t.id: t for t in self.teams_in_league(league_id)}
        table = {
            tid: {"team_id": tid, "played": 0, "won": 0, "drawn": 0, "lost": 0,
                  "gf": 0, "ga": 0, "points": 0, "xg": 0.0, "xga": 0.0}
            for tid in teams
        }
        for m in self.league_history(league_id):
            h, a = table[m.home_id], table[m.away_id]
            h["played"] += 1
            a["played"] += 1
            h["gf"] += m.home_goals
            h["ga"] += m.away_goals
            a["gf"] += m.away_goals
            a["ga"] += m.home_goals
            h["xg"] += m.home_stats.xg
            h["xga"] += m.away_stats.xg
            a["xg"] += m.away_stats.xg
            a["xga"] += m.home_stats.xg
            if m.result == "H":
                h["won"] += 1
                a["lost"] += 1
                h["points"] += 3
            elif m.result == "A":
                a["won"] += 1
                h["lost"] += 1
                a["points"] += 3
            else:
                h["drawn"] += 1
                a["drawn"] += 1
                h["points"] += 1
                a["points"] += 1
        rows = list(table.values())
        for r in rows:
            r["gd"] = r["gf"] - r["ga"]
            r["xg"] = round(r["xg"], 1)
            r["xga"] = round(r["xga"], 1)
        rows.sort(key=lambda r: (r["points"], r["gd"], r["gf"]), reverse=True)
        for i, r in enumerate(rows, start=1):
            r["position"] = i
        return rows


@lru_cache
def get_store() -> DataStore:
    settings = get_settings()
    return DataStore(generate_universe(settings.data_seed))
