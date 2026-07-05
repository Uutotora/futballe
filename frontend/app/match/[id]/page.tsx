"use client";

import Link from "next/link";

import { FactorsPanel } from "@/components/match/FactorsPanel";
import { FormAndH2H } from "@/components/match/FormAndH2H";
import { GoalsDistribution } from "@/components/match/GoalsDistribution";
import { KeyPlayers } from "@/components/match/KeyPlayers";
import { MarketsPanel } from "@/components/match/MarketsPanel";
import { MatchHeader } from "@/components/match/MatchHeader";
import { ModelComparison } from "@/components/match/ModelComparison";
import { MonteCarloPanel } from "@/components/match/MonteCarloPanel";
import { Narrative } from "@/components/match/Narrative";
import { ScoreMatrix } from "@/components/match/ScoreMatrix";
import { ShotMap } from "@/components/match/ShotMap";
import { StatComparison } from "@/components/match/StatComparison";
import { TeamRadar } from "@/components/match/TeamRadar";
import { Container, Reveal, Skeleton } from "@/components/ui";
import { useMatch } from "@/lib/queries";

export default function MatchPage({ params }: { params: { id: string } }) {
  const { data, isLoading, isError } = useMatch(params.id);

  if (isError) {
    return (
      <Container className="pt-32 text-center">
        <p className="text-slate-400">Матч не найден.</p>
        <Link href="/matches" className="mt-4 inline-block text-brand-300 hover:text-brand-200">
          ← Ко всем матчам
        </Link>
      </Container>
    );
  }

  return (
    <Container className="pt-24">
      <Link
        href="/matches"
        className="mb-5 inline-flex items-center gap-1.5 text-sm text-slate-400 transition hover:text-white"
      >
        <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none">
          <path d="M19 12H5M11 18l-6-6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
        Все матчи
      </Link>

      {isLoading || !data ? (
        <div className="space-y-6">
          <Skeleton className="h-80 rounded-4xl" />
          <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
            <Skeleton className="h-96" />
            <Skeleton className="h-96" />
          </div>
        </div>
      ) : (
        <>
          <Reveal>
            <MatchHeader data={data} />
          </Reveal>

          <div className="mt-6">
            <Reveal>
              <Narrative prediction={data.prediction} />
            </Reveal>
          </div>

          <div className="mt-6 grid gap-6 lg:grid-cols-[1.55fr_1fr]">
            {/* Main column */}
            <div className="space-y-6">
              <Reveal>
                <MarketsPanel data={data} />
              </Reveal>
              <div className="grid gap-6 md:grid-cols-2">
                <Reveal>
                  <ScoreMatrix data={data} />
                </Reveal>
                <Reveal delay={0.05}>
                  <GoalsDistribution data={data} />
                </Reveal>
              </div>
              <Reveal>
                <StatComparison data={data} />
              </Reveal>
              <Reveal>
                <ShotMap data={data} />
              </Reveal>
              <Reveal>
                <FormAndH2H data={data} />
              </Reveal>
              <Reveal>
                <ModelComparison prediction={data.prediction} />
              </Reveal>
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              <Reveal delay={0.05}>
                <MonteCarloPanel data={data} />
              </Reveal>
              <Reveal delay={0.05}>
                <FactorsPanel prediction={data.prediction} />
              </Reveal>
              <Reveal delay={0.05}>
                <TeamRadar home={data.home} away={data.away} />
              </Reveal>
              <Reveal delay={0.05}>
                <KeyPlayers data={data} />
              </Reveal>
            </div>
          </div>
        </>
      )}
    </Container>
  );
}
