"""Contextual feature engineering.

The base attack/defence model produces a pair of expected-goal rates from long-
run team strength. Real matches are shifted by context: recent form, rest and
fixture congestion, key absences, weather, the crowd and what is at stake. Each
factor here returns a bounded *multiplier* on the home and away scoring rates
together with a human-readable note, so the effect can later be explained and
audited (nothing is a black box).
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.entities import Fixture, PlayedMatch, Team
from app.domain.enums import MatchImportance, Position, WeatherType


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


@dataclass(frozen=True)
class FeatureEffect:
    name: str
    label: str
    home_mult: float
    away_mult: float
    note: str


@dataclass(frozen=True)
class FormSummary:
    played: int
    points: int
    ppg: float
    goals_for: int
    goals_against: int
    xg_for: float
    xg_against: float
    form_index: float             # -1 (poor) .. +1 (excellent)
    results: str                  # e.g. "WWDLW", most recent last


def summarise_form(team_id: str, recent: list[PlayedMatch], window: int = 5) -> FormSummary:
    """Recency-weighted form from a team's most recent matches."""
    matches = sorted(recent, key=lambda m: m.kickoff)[-window:]
    pts = gf = ga = 0
    xgf = xga = 0.0
    letters: list[str] = []
    weighted_diff = 0.0
    weight_total = 0.0
    for i, m in enumerate(matches):
        is_home = m.home_id == team_id
        my = m.home_stats if is_home else m.away_stats
        opp = m.away_stats if is_home else m.home_stats
        gf += my.goals
        ga += opp.goals
        xgf += my.xg
        xga += opp.xg
        if my.goals > opp.goals:
            pts += 3
            letters.append("W")
            res = 1.0
        elif my.goals == opp.goals:
            pts += 1
            letters.append("D")
            res = 0.0
        else:
            letters.append("L")
            res = -1.0
        w = (i + 1)  # linear recency weight, latest heaviest
        # Blend hard result with xG differential (performance, not just outcome).
        xg_signal = _clamp((my.xg - opp.xg) / 2.0, -1.0, 1.0)
        weighted_diff += w * (0.6 * res + 0.4 * xg_signal)
        weight_total += w
    played = len(matches)
    ppg = pts / played if played else 0.0
    form_index = _clamp(weighted_diff / weight_total, -1.0, 1.0) if weight_total else 0.0
    return FormSummary(played, pts, ppg, gf, ga, xgf, xga, form_index, "".join(letters))


def form_effect(home_form: FormSummary, away_form: FormSummary) -> FeatureEffect:
    # Each 1.0 of form index nudges attacking output by up to ~12%.
    hm = _clamp(1.0 + 0.12 * home_form.form_index, 0.82, 1.18)
    am = _clamp(1.0 + 0.12 * away_form.form_index, 0.82, 1.18)
    lead = "дома" if home_form.form_index >= away_form.form_index else "в гостях"
    return FeatureEffect(
        "form", "Форма", hm, am,
        f"Форма {home_form.results or '—'} vs {away_form.results or '—'} — импульс на стороне {lead}.",
    )


def home_advantage_effect(fixture: Fixture, home: Team) -> FeatureEffect:
    # Crowd scales with capacity and is amplified for high-stakes fixtures.
    capacity_factor = _clamp(fixture.venue.capacity / 45000.0, 0.5, 1.4)
    stakes = {
        MatchImportance.LOW: 0.85,
        MatchImportance.NORMAL: 1.0,
        MatchImportance.HIGH: 1.1,
        MatchImportance.DERBY: 1.2,
        MatchImportance.TITLE_DECIDER: 1.25,
        MatchImportance.RELEGATION_SIXPOINTER: 1.2,
    }[fixture.importance]
    boost = (home.home_advantage - 1.0) * capacity_factor * stakes
    hm = _clamp(1.0 + boost, 1.0, 1.35)
    am = _clamp(1.0 - boost * 0.55, 0.78, 1.0)
    return FeatureEffect(
        "home_advantage", "Домашнее поле", hm, am,
        f"{fixture.venue.name} ({fixture.venue.capacity:,} мест) — фактор трибун ×{hm:.2f}.".replace(",", " "),
    )


def fatigue_effect(fixture: Fixture) -> FeatureEffect:
    def penalty(rest_days: int, matches_14d: int) -> float:
        # Ideal rest ~4 days. Penalise short rest and congestion.
        rest_pen = _clamp((4 - rest_days) * 0.02, -0.03, 0.09)   # <4 days hurts
        cong_pen = _clamp((matches_14d - 2) * 0.025, 0.0, 0.08)  # >2 games in 14d hurts
        return rest_pen + cong_pen

    hp = penalty(fixture.home_rest_days, fixture.home_matches_14d)
    ap = penalty(fixture.away_rest_days, fixture.away_matches_14d)
    hm = _clamp(1.0 - hp, 0.85, 1.05)
    am = _clamp(1.0 - ap, 0.85, 1.05)
    fresher = "хозяева" if hp < ap else "гости"
    return FeatureEffect(
        "fatigue", "Отдых и календарь", hm, am,
        f"Отдых {fixture.home_rest_days}д/{fixture.away_rest_days}д, игр за 14 дней "
        f"{fixture.home_matches_14d}/{fixture.away_matches_14d} — свежее {fresher}.",
    )


def _absence_impact(team: Team) -> tuple[float, float, list[str]]:
    """Return (attack_loss_share, defence_loss_share, names) from missing players."""
    absent = team.key_absences
    if not absent:
        return 0.0, 0.0, []
    total_xgi = sum(p.xgi_per_90 * p.minutes for p in team.players) or 1.0
    total_def = sum(p.rating * p.minutes for p in team.players
                    if p.position in (Position.DEFENDER, Position.GOALKEEPER)) or 1.0
    attack_loss = sum(p.xgi_per_90 * p.minutes for p in absent) / total_xgi
    defence_loss = sum(p.rating * p.minutes for p in absent
                       if p.position in (Position.DEFENDER, Position.GOALKEEPER)) / total_def
    names = [p.name for p in sorted(absent, key=lambda x: x.rating, reverse=True)[:3]]
    return attack_loss, defence_loss, names


def absence_effect(home: Team, away: Team) -> FeatureEffect:
    h_att, h_def, h_names = _absence_impact(home)
    a_att, a_def, a_names = _absence_impact(away)
    # Missing attackers cut own scoring; missing defenders let the opponent score.
    hm = _clamp(1.0 - 0.6 * h_att + 0.4 * a_def, 0.7, 1.25)
    am = _clamp(1.0 - 0.6 * a_att + 0.4 * h_def, 0.7, 1.25)
    parts = []
    if h_names:
        parts.append(f"без {', '.join(h_names)}")
    if a_names:
        parts.append(f"соперник без {', '.join(a_names)}")
    note = "; ".join(parts) if parts else "оба состава в оптимальном виде."
    return FeatureEffect("absences", "Отсутствующие игроки", hm, am, note.capitalize())


def weather_effect(fixture: Fixture) -> FeatureEffect:
    w = fixture.weather
    damp = {
        WeatherType.CLEAR: 1.0,
        WeatherType.CLOUDY: 1.0,
        WeatherType.WIND: 0.96,
        WeatherType.RAIN: 0.95,
        WeatherType.HEAVY_RAIN: 0.90,
        WeatherType.SNOW: 0.88,
    }[w.type]
    if w.wind_kph > 35:
        damp -= 0.03
    damp = _clamp(damp, 0.83, 1.0)
    label = {
        WeatherType.CLEAR: "ясно",
        WeatherType.CLOUDY: "облачно",
        WeatherType.WIND: "ветрено",
        WeatherType.RAIN: "дождь",
        WeatherType.HEAVY_RAIN: "ливень",
        WeatherType.SNOW: "снег",
    }[w.type]
    return FeatureEffect(
        "weather", "Погода", damp, damp,
        f"{label}, {w.temperature_c:.0f}°C, ветер {w.wind_kph:.0f} км/ч — "
        + ("условия давят на результативность." if damp < 0.99 else "нейтральные условия."),
    )


def motivation_effect(fixture: Fixture) -> FeatureEffect:
    # High-stakes matches tend to be tighter and lower-scoring (more caution).
    damp = {
        MatchImportance.LOW: 1.02,
        MatchImportance.NORMAL: 1.0,
        MatchImportance.HIGH: 0.98,
        MatchImportance.DERBY: 0.96,
        MatchImportance.TITLE_DECIDER: 0.95,
        MatchImportance.RELEGATION_SIXPOINTER: 0.95,
    }[fixture.importance]
    labels = {
        MatchImportance.LOW: "низкая важность",
        MatchImportance.NORMAL: "рядовой матч",
        MatchImportance.HIGH: "важный матч",
        MatchImportance.DERBY: "дерби",
        MatchImportance.TITLE_DECIDER: "матч за титул",
        MatchImportance.RELEGATION_SIXPOINTER: "матч за выживание",
    }
    return FeatureEffect(
        "motivation", "Мотивация и важность", damp, damp,
        f"{labels[fixture.importance]} — "
        + ("повышенная осторожность обеих команд." if damp < 1.0 else "открытая игра."),
    )
