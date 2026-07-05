"""Deterministic realistic data generator.

Builds a self-consistent football universe from a single seed: leagues, teams
with latent attack/defence strengths, full squads with per-player season output,
a complete double round-robin of played matches (goals, xG and a full box score
sampled from those latent strengths) and a set of upcoming fixtures with venue,
weather, referee, congestion and stakes. Because the box scores are generated
*from* the latent strengths, the ML layer can recover them from history — the
models are learning a real signal, not noise.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

import numpy as np

from app.data import catalog
from app.domain.entities import (
    Fixture,
    League,
    MatchStats,
    PlayedMatch,
    Player,
    Team,
    Venue,
    WeatherConditions,
)
from app.domain.enums import MatchImportance, Position, WeatherType

BASE_HOME = 1.45
BASE_AWAY = 1.12
SEASON_MATCHES = 30
SEASON_START = datetime(2025, 8, 9, 15, 0)

_SQUAD_TEMPLATE = (
    [Position.GOALKEEPER] * 3
    + [Position.DEFENDER] * 7
    + [Position.MIDFIELDER] * 7
    + [Position.FORWARD] * 5
)
_SCORING_RATE = {Position.GOALKEEPER: 0.0, Position.DEFENDER: 0.05,
                 Position.MIDFIELDER: 0.17, Position.FORWARD: 0.46}
_ASSIST_RATE = {Position.GOALKEEPER: 0.0, Position.DEFENDER: 0.07,
                Position.MIDFIELDER: 0.22, Position.FORWARD: 0.18}


@dataclass
class Universe:
    leagues: dict[str, League] = field(default_factory=dict)
    teams: dict[str, Team] = field(default_factory=dict)
    matches: list[PlayedMatch] = field(default_factory=list)
    fixtures: dict[str, Fixture] = field(default_factory=dict)


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, float(x)))


def _age_value_factor(age: float) -> float:
    """Market-value multiplier peaking around 26 (a typical prime)."""
    return _clamp(1.0 - ((age - 26.0) ** 2) * 0.015, 0.35, 1.0)


def _make_players(rng: np.random.Generator, team_idx: int, squad_value: float,
                  attack_strength: float) -> list[Player]:
    players: list[Player] = []
    quality = _clamp(0.5 + squad_value / 600.0, 0.55, 1.9)
    order = list(range(len(_SQUAD_TEMPLATE)))
    for slot, pos in enumerate(_SQUAD_TEMPLATE):
        # Starters (first of each positional block) get the most minutes.
        depth_rank = slot
        starter = depth_rank in (0, 3, 4, 5, 10, 11, 12, 13, 17, 18, 19)
        rating = _clamp(rng.normal(6.6 + 0.7 * quality, 0.32), 5.8, 8.4)
        age = float(_clamp(rng.normal(25.5, 3.6), 17, 37))
        if starter:
            minutes = int(_clamp(rng.normal(SEASON_MATCHES * 82, 220), 400, SEASON_MATCHES * 90))
        else:
            minutes = int(_clamp(rng.normal(SEASON_MATCHES * 28, 300), 60, SEASON_MATCHES * 70))
        q = _clamp((rating - 6.0) / 2.0, 0.15, 1.7)
        exp_goals = _SCORING_RATE[pos] * (minutes / 90) * q * attack_strength
        exp_assists = _ASSIST_RATE[pos] * (minutes / 90) * q * (0.6 + 0.4 * attack_strength)
        goals = int(rng.poisson(max(exp_goals, 0.0)))
        assists = int(rng.poisson(max(exp_assists, 0.0)))
        xg = _clamp(rng.normal(exp_goals, 0.6 + 0.2 * exp_goals), 0.0, 40.0)
        xa = _clamp(rng.normal(exp_assists, 0.5), 0.0, 25.0)
        shots = int(_clamp(xg / 0.11 + rng.normal(0, 3), 0, 160))
        key_passes = int(_clamp(xa / 0.09 + rng.normal(0, 4), 0, 150))
        market_value = _clamp(((rating - 5.9) ** 2) * 26 * _age_value_factor(age)
                              * (0.6 + 0.5 * quality), 0.3, 190.0)
        players.append(
            Player(
                id=f"p{team_idx:02d}{slot:02d}",
                name=_player_name(rng),
                position=pos,
                age=int(round(age)),
                market_value_m=round(market_value, 1),
                rating=round(rating, 2),
                minutes=minutes,
                goals=goals,
                assists=assists,
                xg=round(xg, 2),
                xa=round(xa, 2),
                shots=shots,
                key_passes=key_passes,
                available=True,
            )
        )

    # Inject a handful of unavailabilities (injury / suspension), occasionally key.
    n_out = int(rng.integers(0, 4))
    if n_out:
        idx = rng.choice(len(players), size=min(n_out, len(players)), replace=False)
        for i in idx:
            players[int(i)].available = False
            players[int(i)].unavailable_reason = rng.choice(
                ["травма", "дисквалификация", "мышечное повреждение", "недомогание"]
            )
    return players


def _player_name(rng: np.random.Generator) -> str:
    first = catalog.FIRST_NAMES[int(rng.integers(len(catalog.FIRST_NAMES)))]
    last = catalog.LAST_NAMES[int(rng.integers(len(catalog.LAST_NAMES)))]
    return f"{first} {last}"


def _make_team(rng: np.random.Generator, global_idx: int, league_id: str, city: str) -> Team:
    suffix = catalog.TEAM_SUFFIXES[int(rng.integers(len(catalog.TEAM_SUFFIXES)))]
    name = f"{city} {suffix}"
    attack_strength = _clamp(rng.normal(1.0, 0.19), 0.62, 1.5)
    defense_strength = _clamp(rng.normal(1.0, 0.18), 0.62, 1.5)
    home_advantage = float(_clamp(rng.normal(1.11, 0.03), 1.04, 1.2))
    strength = (attack_strength + defense_strength) / 2
    squad_value = _clamp(rng.normal(strength * 620 - 320, 130), 55, 1150)
    capacity = int(_clamp(rng.normal(22000 + squad_value * 42, 6000), 14000, 82000))
    primary, secondary = catalog.team_colors(global_idx)
    venue = Venue(
        name=f"{city} {'Arena' if global_idx % 2 else 'Park'}",
        city=city,
        capacity=capacity,
        latitude=round(float(rng.uniform(36, 55)), 3),
        longitude=round(float(rng.uniform(-9, 15)), 3),
    )
    team = Team(
        id=f"t{global_idx:03d}",
        name=name,
        short_name=catalog.short_code(name),
        league_id=league_id,
        venue=venue,
        primary_color=primary,
        secondary_color=secondary,
        founded=int(rng.integers(1888, 1975)),
        squad_value_m=round(squad_value, 1),
        avg_age=round(float(rng.uniform(24.6, 28.2)), 1),
        attack_strength=round(attack_strength, 3),
        defense_strength=round(defense_strength, 3),
        home_advantage=round(home_advantage, 3),
        players=_make_players(rng, global_idx, squad_value, attack_strength),
    )
    return team


# -- Match simulation ------------------------------------------------------
def _round_robin(ids: list[str]) -> list[list[tuple[str, str]]]:
    """Circle-method single round-robin schedule -> list of rounds."""
    teams = list(ids)
    if len(teams) % 2:
        teams.append("_BYE_")
    n = len(teams)
    rounds = []
    for r in range(n - 1):
        pairs = []
        for i in range(n // 2):
            a, b = teams[i], teams[n - 1 - i]
            if a != "_BYE_" and b != "_BYE_":
                # Alternate home/away by round for balance.
                pairs.append((a, b) if (r + i) % 2 == 0 else (b, a))
        rounds.append(pairs)
        teams.insert(1, teams.pop())  # rotate, keeping first fixed
    return rounds


def _sample_match_stats(rng: np.random.Generator, lam: float, opp_lam: float,
                        strength: float, possession: float, importance_fouls: float
                        ) -> tuple[MatchStats, int, float]:
    # Shared latent rate -> goals and xG both derive from mu (so xG tracks goals).
    mu = float(_clamp(rng.gamma(shape=9.0, scale=max(lam, 0.05) / 9.0), 0.05, 5.5))
    goals = int(rng.poisson(mu))
    xg = round(_clamp(mu * rng.normal(1.0, 0.09), 0.1, 5.5), 2)
    shots = int(_clamp(round(xg / 0.10 + rng.normal(0, 2)), 2, 32))
    shots_on_target = int(_clamp(max(goals, round(shots * rng.uniform(0.32, 0.46))), goals, shots))
    passes = int(_clamp(possession / 100 * rng.normal(1000, 90), 250, 900))
    pass_accuracy = round(_clamp(78 + 9 * (strength - 1) + rng.normal(0, 2.5), 68, 93), 1)
    corners = int(rng.poisson(_clamp(4.4 * strength * possession / 50, 1, 14)))
    fouls = int(rng.poisson(_clamp(11 + importance_fouls + rng.normal(0, 1.5), 5, 22)))
    yellow = int(rng.poisson(_clamp(fouls * 0.15 + importance_fouls * 0.1, 0, 7)))
    red = int(rng.poisson(0.07 + importance_fouls * 0.02))
    offsides = int(rng.poisson(_clamp(2.1 * strength, 0, 8)))
    tackles = int(rng.poisson(_clamp(17 / max(strength, 0.6), 6, 30)))
    interceptions = int(rng.poisson(_clamp(9 / max(strength, 0.6), 3, 20)))
    # Saves computed against opponent later; store a placeholder derived from opp_lam.
    saves = int(_clamp(round(opp_lam / 0.11 * rng.uniform(0.28, 0.4)), 0, 12))
    stats = MatchStats(
        goals=goals, xg=xg, shots=shots, shots_on_target=shots_on_target,
        possession=round(possession, 1), pass_accuracy=pass_accuracy, passes=passes,
        corners=corners, fouls=fouls, yellow_cards=min(yellow, 6), red_cards=min(red, 2),
        offsides=offsides, saves=saves, tackles=tackles, interceptions=interceptions,
    )
    return stats, goals, xg


def _simulate_match(rng: np.random.Generator, home: Team, away: Team, league_id: str,
                    season: str, matchday: int, kickoff: datetime, idx: int) -> PlayedMatch:
    lam_home = _clamp(BASE_HOME * home.attack_strength * home.home_advantage / away.defense_strength, 0.2, 4.6)
    lam_away = _clamp(BASE_AWAY * away.attack_strength / (home.defense_strength * (1 + (home.home_advantage - 1) * 0.5)), 0.15, 4.2)
    poss_home = _clamp(50 + 8 * (home.attack_strength - away.attack_strength) + rng.normal(0, 4), 30, 72)
    poss_away = 100 - poss_home
    hs, hg, _ = _sample_match_stats(rng, lam_home, lam_away, home.attack_strength, poss_home, 0.0)
    as_, ag, _ = _sample_match_stats(rng, lam_away, lam_home, away.attack_strength, poss_away, 0.0)
    return PlayedMatch(
        id=f"m{league_id}-{idx:04d}",
        league_id=league_id,
        season=season,
        matchday=matchday,
        kickoff=kickoff,
        home_id=home.id,
        away_id=away.id,
        home_stats=hs,
        away_stats=as_,
    )


def _make_fixture(rng: np.random.Generator, universe: Universe, home: Team, away: Team,
                  league_id: str, season: str, matchday: int, kickoff: datetime,
                  importance: MatchImportance, idx: int) -> Fixture:
    weather_types = [WeatherType.CLEAR, WeatherType.CLOUDY, WeatherType.RAIN,
                     WeatherType.HEAVY_RAIN, WeatherType.SNOW, WeatherType.WIND]
    weather_type = weather_types[int(rng.choice(len(weather_types),
                                                p=[0.34, 0.28, 0.16, 0.07, 0.05, 0.10]))]
    weather = WeatherConditions(
        type=weather_type,
        temperature_c=round(float(rng.uniform(3, 27)), 1),
        wind_kph=round(float(rng.uniform(2, 45)), 1),
        humidity=round(float(rng.uniform(40, 92)), 1),
        precipitation_mm=round(float(rng.uniform(0, 12) if weather_type in
                          (WeatherType.RAIN, WeatherType.HEAVY_RAIN, WeatherType.SNOW) else 0), 1),
    )

    def rest_and_congestion(team_id: str) -> tuple[int, int]:
        played = [m for m in universe.matches
                  if (m.home_id == team_id or m.away_id == team_id) and m.kickoff < kickoff]
        if not played:
            return 6, 1
        last = max(played, key=lambda m: m.kickoff)
        rest = max((kickoff - last.kickoff).days, 2)
        window_start = kickoff - timedelta(days=14)
        cong = sum(1 for m in played if m.kickoff >= window_start)
        return min(rest, 10), max(cong, 1)

    h_rest, h_cong = rest_and_congestion(home.id)
    a_rest, a_cong = rest_and_congestion(away.id)
    return Fixture(
        id=f"f{league_id}-{idx:03d}",
        league_id=league_id,
        season=season,
        matchday=matchday,
        kickoff=kickoff,
        home_id=home.id,
        away_id=away.id,
        venue=home.venue,
        weather=weather,
        referee=catalog.REFEREES[int(rng.integers(len(catalog.REFEREES)))],
        importance=importance,
        home_rest_days=h_rest,
        away_rest_days=a_rest,
        home_matches_14d=h_cong,
        away_matches_14d=a_cong,
        status="scheduled",
    )


def generate_universe(seed: int) -> Universe:
    rng = np.random.default_rng(seed)
    universe = Universe()
    season = "2025/26"
    global_idx = 0

    # Teams & leagues.
    league_team_ids: dict[str, list[str]] = {}
    for (lid, lname, country, tier, cities) in catalog.LEAGUES:
        team_ids = []
        for city in cities:
            team = _make_team(rng, global_idx, lid, city)
            universe.teams[team.id] = team
            team_ids.append(team.id)
            global_idx += 1
        league_team_ids[lid] = team_ids
        universe.leagues[lid] = League(
            id=lid, name=lname, country=country, tier=tier,
            logo_hint=lname[:2].upper(), season=season, team_ids=team_ids,
        )

    # Played matches: double round-robin per league.
    for lid, team_ids in league_team_ids.items():
        rounds = _round_robin(team_ids)
        schedule = rounds + [[(b, a) for (a, b) in rnd] for rnd in rounds]  # reverse fixtures
        idx = 0
        for matchday, pairs in enumerate(schedule, start=1):
            kickoff = SEASON_START + timedelta(days=7 * (matchday - 1))
            for slot, (hid, aid) in enumerate(pairs):
                ko = kickoff + timedelta(hours=slot * 2)
                match = _simulate_match(rng, universe.teams[hid], universe.teams[aid],
                                        lid, season, matchday, ko, idx)
                universe.matches.append(match)
                idx += 1

    # Upcoming fixtures: one hypothetical next matchday per league.
    last_date = max(m.kickoff for m in universe.matches)
    for lid, team_ids in league_team_ids.items():
        standings = _quick_standings(universe, team_ids)
        rank = {tid: i for i, (tid, _) in enumerate(standings)}
        shuffled = list(team_ids)
        rng.shuffle(shuffled)
        pairs = [(shuffled[i], shuffled[i + 1]) for i in range(0, len(shuffled) - 1, 2)]
        for k, (hid, aid) in enumerate(pairs):
            ko = last_date + timedelta(days=4 + int(rng.integers(0, 4)), hours=int(rng.integers(0, 6)))
            importance = _fixture_importance(rng, rank[hid], rank[aid], len(team_ids))
            fixture = _make_fixture(rng, universe, universe.teams[hid], universe.teams[aid],
                                    lid, season, 999, ko, importance, k)
            universe.fixtures[fixture.id] = fixture

    return universe


def _quick_standings(universe: Universe, team_ids: list[str]) -> list[tuple[str, int]]:
    pts = {tid: 0 for tid in team_ids}
    for m in universe.matches:
        if m.home_id not in pts:
            continue
        if m.result == "H":
            pts[m.home_id] += 3
        elif m.result == "A":
            pts[m.away_id] += 3
        else:
            pts[m.home_id] += 1
            pts[m.away_id] += 1
    return sorted(pts.items(), key=lambda kv: kv[1], reverse=True)


def _fixture_importance(rng: np.random.Generator, rank_h: int, rank_a: int, n: int) -> MatchImportance:
    top = n // 4
    bottom = n - n // 4
    if rank_h < 2 and rank_a < 2:
        return MatchImportance.TITLE_DECIDER
    if rank_h >= bottom and rank_a >= bottom:
        return MatchImportance.RELEGATION_SIXPOINTER
    if rng.random() < 0.18:
        return MatchImportance.DERBY
    if rank_h < top and rank_a < top:
        return MatchImportance.HIGH
    return MatchImportance.NORMAL
