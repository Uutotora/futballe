// Mirrors backend/app/schemas/responses.py — the API contract.

export interface Venue { name: string; city: string; capacity: number }
export interface Weather {
  type: string; temperature_c: number; wind_kph: number;
  humidity: number; precipitation_mm: number;
}
export interface League {
  id: string; name: string; country: string; tier: number;
  season: string; team_count: number;
}
export interface TeamSummary {
  id: string; name: string; short_name: string; league_id: string;
  primary_color: string; secondary_color: string; elo: number | null;
}
export interface Player {
  id: string; name: string; position: string; age: number;
  market_value_m: number; rating: number; minutes: number;
  goals: number; assists: number; xg: number; xa: number;
  xgi_per_90: number; available: boolean; unavailable_reason: string | null;
}
export interface Form {
  results: string; played: number; points: number; ppg: number;
  goals_for: number; goals_against: number; xg_for: number;
  xg_against: number; form_index: number;
}
export interface TeamDetail extends TeamSummary {
  venue: Venue; founded: number; squad_value_m: number; avg_age: number;
  attack_strength: number; defense_strength: number; home_advantage: number;
  form: Form; players: Player[]; key_absences: Player[];
}
export interface StandingRow {
  position: number; team: TeamSummary; played: number; won: number;
  drawn: number; lost: number; gf: number; ga: number; gd: number;
  points: number; xg: number; xga: number;
}
export interface MatchStats {
  goals: number; xg: number; shots: number; shots_on_target: number;
  possession: number; pass_accuracy: number; passes: number; corners: number;
  fouls: number; yellow_cards: number; red_cards: number; offsides: number;
  saves: number; tackles: number; interceptions: number;
}
export interface PlayedMatch {
  id: string; league_id: string; matchday: number; kickoff: string;
  home: TeamSummary; away: TeamSummary;
  home_stats: MatchStats; away_stats: MatchStats; result: string;
}
export interface Fixture {
  id: string; league_id: string; league_name: string; matchday: number;
  kickoff: string; home: TeamSummary; away: TeamSummary; venue: Venue;
  weather: Weather; referee: string; importance: string;
  home_rest_days: number; away_rest_days: number; status: string;
}
export interface Interval { value: number; low: number; high: number }
export interface Outcome { home: number; draw: number; away: number }
export interface Totals { line: number; over: number; under: number }
export interface CorrectScore { home_goals: number; away_goals: number; probability: number }
export interface ModelComparison {
  name: string; home: number; draw: number; away: number;
  log_loss_cv: number; weight: number;
}
export interface Factor {
  name: string; label: string; delta_home_win: number;
  home_multiplier: number; away_multiplier: number; note: string;
}
export interface DangerPlayer {
  id: string; name: string; team_id: string; position: string;
  threat: number; xgi_per_90: number; goals: number; assists: number; rating: number;
}
export interface MonteCarlo {
  simulations: number; outcome: Outcome; outcome_ci: Record<string, Interval>;
  btts_yes: Interval; over_2_5: Interval;
  expected_home_goals: number; expected_away_goals: number;
  top_scorelines: CorrectScore[];
}
export interface Prediction {
  fixture_id: string; generated_at: string;
  expected_home_goals: number; expected_away_goals: number;
  outcome: Outcome; outcome_ci: Record<string, Interval>;
  most_likely_score: CorrectScore; top_scorelines: CorrectScore[];
  totals: Totals[]; btts_yes: number; btts_no: number;
  total_goals_distribution: number[]; score_matrix: number[][];
  models: ModelComparison[]; factors: Factor[]; monte_carlo: MonteCarlo;
  home_win_prob_base: number; confidence: number;
  danger_players: DangerPlayer[]; narrative: string[];
}
export interface Shot { x: number; y: number; xg: number; team: string }
export interface MatchPage {
  fixture: Fixture; home: TeamDetail; away: TeamDetail;
  home_position: number | null; away_position: number | null;
  prediction: Prediction; head_to_head: PlayedMatch[];
  home_recent: PlayedMatch[]; away_recent: PlayedMatch[]; shot_map: Shot[];
}
export interface FixtureCard {
  fixture: Fixture; outcome: Outcome;
  expected_home_goals: number; expected_away_goals: number;
  most_likely_score: CorrectScore; confidence: number;
  btts_yes: number; over_2_5: number;
}
export interface TrendingTeam {
  team: TeamSummary; league_name: string; form: Form; elo: number;
}
export interface PlatformStats {
  leagues: number; teams: number; players: number; matches_analyzed: number;
  fixtures_upcoming: number; monte_carlo_per_match: number; models: number;
}
export interface Overview {
  stats: PlatformStats; featured: FixtureCard[]; top_predictions: FixtureCard[];
  trending: TrendingTeam[]; recent_results: PlayedMatch[];
}
