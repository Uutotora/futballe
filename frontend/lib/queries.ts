import { useQuery } from "@tanstack/react-query";

import { api } from "./api";

const HOUR = 1000 * 60 * 60;

export const useOverview = () =>
  useQuery({ queryKey: ["overview"], queryFn: api.overview, staleTime: HOUR });

export const useLeagues = () =>
  useQuery({ queryKey: ["leagues"], queryFn: api.leagues, staleTime: HOUR });

export const useFixtures = () =>
  useQuery({ queryKey: ["fixtures"], queryFn: api.fixtures, staleTime: HOUR });

export const useStandings = (leagueId?: string) =>
  useQuery({
    queryKey: ["standings", leagueId],
    queryFn: () => api.standings(leagueId!),
    enabled: !!leagueId,
    staleTime: HOUR,
  });

export const useMatch = (fixtureId: string) =>
  useQuery({
    queryKey: ["match", fixtureId],
    queryFn: () => api.match(fixtureId),
    staleTime: HOUR,
  });
