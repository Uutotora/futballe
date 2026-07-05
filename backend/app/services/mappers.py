"""Pure mapping functions: domain / ML result objects -> API schemas."""

from __future__ import annotations

from app.domain.entities import Fixture, MatchStats, PlayedMatch, Player, Team
from app.ml.features import FormSummary
from app.ml.results import PredictionResult
from app.schemas.responses import (
    CorrectScoreOut,
    DangerPlayerOut,
    FactorOut,
    FixtureOut,
    FormOut,
    IntervalOut,
    LeagueOut,
    MatchStatsOut,
    ModelComparisonOut,
    MonteCarloOut,
    OutcomeOut,
    PlayedMatchOut,
    PlayerOut,
    PredictionOut,
    StandingRow,
    TeamDetail,
    TeamSummary,
    TotalsOut,
    VenueOut,
    WeatherOut,
)


def league_out(lg) -> LeagueOut:
    return LeagueOut(id=lg.id, name=lg.name, country=lg.country, tier=lg.tier,
                     season=lg.season, team_count=len(lg.team_ids))


def venue_out(v) -> VenueOut:
    return VenueOut(name=v.name, city=v.city, capacity=v.capacity)


def weather_out(w) -> WeatherOut:
    return WeatherOut(type=w.type.value, temperature_c=w.temperature_c, wind_kph=w.wind_kph,
                      humidity=w.humidity, precipitation_mm=w.precipitation_mm)


def team_summary(team: Team, elo: float | None = None) -> TeamSummary:
    return TeamSummary(
        id=team.id, name=team.name, short_name=team.short_name, league_id=team.league_id,
        primary_color=team.primary_color, secondary_color=team.secondary_color,
        elo=round(elo, 1) if elo is not None else None,
    )


def player_out(p: Player) -> PlayerOut:
    return PlayerOut(
        id=p.id, name=p.name, position=p.position.value, age=p.age,
        market_value_m=p.market_value_m, rating=p.rating, minutes=p.minutes,
        goals=p.goals, assists=p.assists, xg=p.xg, xa=p.xa,
        xgi_per_90=round(p.xgi_per_90, 2), available=p.available,
        unavailable_reason=p.unavailable_reason,
    )


def form_out(f: FormSummary) -> FormOut:
    return FormOut(
        results=f.results, played=f.played, points=f.points, ppg=round(f.ppg, 2),
        goals_for=f.goals_for, goals_against=f.goals_against,
        xg_for=round(f.xg_for, 1), xg_against=round(f.xg_against, 1),
        form_index=round(f.form_index, 3),
    )


def team_detail(team: Team, elo: float, form: FormSummary) -> TeamDetail:
    return TeamDetail(
        **team_summary(team, elo).model_dump(),
        venue=venue_out(team.venue), founded=team.founded, squad_value_m=team.squad_value_m,
        avg_age=team.avg_age, attack_strength=team.attack_strength,
        defense_strength=team.defense_strength, home_advantage=team.home_advantage,
        form=form_out(form),
        players=[player_out(p) for p in sorted(team.players, key=lambda x: x.rating, reverse=True)],
        key_absences=[player_out(p) for p in team.key_absences],
    )


def match_stats_out(s: MatchStats) -> MatchStatsOut:
    return MatchStatsOut(
        goals=s.goals, xg=s.xg, shots=s.shots, shots_on_target=s.shots_on_target,
        possession=s.possession, pass_accuracy=s.pass_accuracy, passes=s.passes,
        corners=s.corners, fouls=s.fouls, yellow_cards=s.yellow_cards,
        red_cards=s.red_cards, offsides=s.offsides, saves=s.saves,
        tackles=s.tackles, interceptions=s.interceptions,
    )


def played_match_out(m: PlayedMatch, home: TeamSummary, away: TeamSummary) -> PlayedMatchOut:
    return PlayedMatchOut(
        id=m.id, league_id=m.league_id, matchday=m.matchday, kickoff=m.kickoff.isoformat(),
        home=home, away=away, home_stats=match_stats_out(m.home_stats),
        away_stats=match_stats_out(m.away_stats), result=m.result,
    )


def fixture_out(f: Fixture, league_name: str, home: TeamSummary, away: TeamSummary) -> FixtureOut:
    return FixtureOut(
        id=f.id, league_id=f.league_id, league_name=league_name, matchday=f.matchday,
        kickoff=f.kickoff.isoformat(), home=home, away=away, venue=venue_out(f.venue),
        weather=weather_out(f.weather), referee=f.referee, importance=f.importance.value,
        home_rest_days=f.home_rest_days, away_rest_days=f.away_rest_days, status=f.status,
    )


def standing_row(row: dict, team: TeamSummary) -> StandingRow:
    return StandingRow(
        position=row["position"], team=team, played=row["played"], won=row["won"],
        drawn=row["drawn"], lost=row["lost"], gf=row["gf"], ga=row["ga"], gd=row["gd"],
        points=row["points"], xg=row["xg"], xga=row["xga"],
    )


def _interval(i) -> IntervalOut:
    return IntervalOut(value=round(i.value, 4), low=round(i.low, 4), high=round(i.high, 4))


def _outcome(o) -> OutcomeOut:
    return OutcomeOut(home=round(o.home, 4), draw=round(o.draw, 4), away=round(o.away, 4))


def _score(cs) -> CorrectScoreOut:
    return CorrectScoreOut(home_goals=cs.home_goals, away_goals=cs.away_goals,
                           probability=round(cs.probability, 4))


def prediction_out(r: PredictionResult) -> PredictionOut:
    mc = r.monte_carlo
    return PredictionOut(
        fixture_id=r.fixture_id, generated_at=r.generated_at,
        expected_home_goals=r.expected_home_goals, expected_away_goals=r.expected_away_goals,
        outcome=_outcome(r.outcome),
        outcome_ci={k: _interval(v) for k, v in r.outcome_ci.items()},
        most_likely_score=_score(r.most_likely_score),
        top_scorelines=[_score(s) for s in r.top_scorelines],
        totals=[TotalsOut(line=t.line, over=round(t.over, 4), under=round(t.under, 4)) for t in r.totals],
        btts_yes=round(r.btts_yes, 4), btts_no=round(r.btts_no, 4),
        total_goals_distribution=[round(x, 4) for x in r.total_goals_distribution],
        score_matrix=[[round(x, 5) for x in row] for row in r.score_matrix],
        models=[ModelComparisonOut(name=m.name, home=round(m.home, 4), draw=round(m.draw, 4),
                                   away=round(m.away, 4), log_loss_cv=round(m.log_loss_cv, 4),
                                   weight=round(m.weight, 4)) for m in r.models],
        factors=[FactorOut(name=f.name, label=f.label, delta_home_win=f.delta_home_win,
                           home_multiplier=f.home_multiplier, away_multiplier=f.away_multiplier,
                           note=f.note) for f in r.factors],
        monte_carlo=MonteCarloOut(
            simulations=mc.simulations, outcome=_outcome(mc.outcome),
            outcome_ci={k: _interval(v) for k, v in mc.outcome_ci.items()},
            btts_yes=_interval(mc.btts_yes), over_2_5=_interval(mc.over_2_5),
            expected_home_goals=round(mc.expected_home_goals, 3),
            expected_away_goals=round(mc.expected_away_goals, 3),
            top_scorelines=[_score(s) for s in mc.top_scorelines],
        ),
        home_win_prob_base=round(r.home_win_prob_base, 4), confidence=r.confidence,
        danger_players=[DangerPlayerOut(id=d.id, name=d.name, team_id=d.team_id,
                                        position=d.position, threat=d.threat,
                                        xgi_per_90=d.xgi_per_90, goals=d.goals,
                                        assists=d.assists, rating=d.rating)
                        for d in r.danger_players],
        narrative=r.narrative,
    )
