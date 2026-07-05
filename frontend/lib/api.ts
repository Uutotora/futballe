// Typed API client. Uses the live FastAPI backend when NEXT_PUBLIC_API_URL is
// set, and always falls back to the exported static snapshot in /public/data so
// the UI renders identically with or without the Python service running.

import type {
  FixtureCard,
  League,
  MatchPage,
  Overview,
  Prediction,
  StandingRow,
  TeamDetail,
} from "./types";

const API = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "";

async function fetchJson<T>(apiPath: string, staticPath: string): Promise<T> {
  if (API) {
    try {
      const res = await fetch(`${API}${apiPath}`, { cache: "no-store" });
      if (res.ok) return (await res.json()) as T;
    } catch {
      /* fall through to static snapshot */
    }
  }
  const res = await fetch(staticPath);
  if (!res.ok) throw new Error(`Failed to load ${staticPath} (${res.status})`);
  return (await res.json()) as T;
}

export const api = {
  overview: () => fetchJson<Overview>("/api/overview", "/data/overview.json"),
  leagues: () => fetchJson<League[]>("/api/leagues", "/data/leagues.json"),
  fixtures: () => fetchJson<FixtureCard[]>("/api/fixtures", "/data/fixtures.json"),
  standings: (leagueId: string) =>
    fetchJson<StandingRow[]>(
      `/api/leagues/${leagueId}/standings`,
      `/data/standings/${leagueId}.json`,
    ),
  match: (fixtureId: string) =>
    fetchJson<MatchPage>(`/api/matches/${fixtureId}`, `/data/matches/${fixtureId}.json`),
  team: (teamId: string) =>
    fetchJson<TeamDetail>(`/api/teams/${teamId}`, `/data/teams/${teamId}.json`),
  prediction: (fixtureId: string) =>
    fetchJson<Prediction>(
      `/api/fixtures/${fixtureId}/prediction`,
      `/data/matches/${fixtureId}.json`,
    ),
};
