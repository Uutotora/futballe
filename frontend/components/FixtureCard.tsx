"use client";

import Link from "next/link";

import { ProbabilityBar } from "@/components/ProbabilityBar";
import { TeamCrest } from "@/components/TeamCrest";
import { Badge, GlassCard } from "@/components/ui";
import { IMPORTANCE_LABEL, kickoffLabel, pct } from "@/lib/format";
import type { FixtureCard as FixtureCardType } from "@/lib/types";

const IMPORTANCE_TONE: Record<string, "brand" | "violet" | "win" | "draw" | "loss" | "neutral"> = {
  title_decider: "violet",
  derby: "loss",
  high: "brand",
  relegation_sixpointer: "draw",
  normal: "neutral",
  low: "neutral",
};

export function FixtureCard({ card }: { card: FixtureCardType }) {
  const { fixture: f, outcome } = card;
  const ko = kickoffLabel(f.kickoff);
  const fav =
    outcome.home >= outcome.away && outcome.home >= outcome.draw
      ? "home"
      : outcome.away >= outcome.draw
        ? "away"
        : "draw";

  return (
    <Link href={`/match/${f.id}`} className="block">
      <GlassCard hover className="group h-full p-5">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-xs font-medium text-slate-400">{f.league_name}</span>
            {f.importance !== "normal" && (
              <Badge tone={IMPORTANCE_TONE[f.importance]}>{IMPORTANCE_LABEL[f.importance]}</Badge>
            )}
          </div>
          <span className="text-xs text-slate-500">
            {ko.day} · {ko.time}
          </span>
        </div>

        <div className="mb-4 space-y-3">
          <TeamRow
            crest={<TeamCrest team={f.home} size={34} />}
            name={f.home.name}
            elo={f.home.elo}
            prob={outcome.home}
            highlight={fav === "home"}
          />
          <TeamRow
            crest={<TeamCrest team={f.away} size={34} />}
            name={f.away.name}
            elo={f.away.elo}
            prob={outcome.away}
            highlight={fav === "away"}
          />
        </div>

        <ProbabilityBar outcome={outcome} compact />

        <div className="mt-4 flex items-center justify-between border-t border-white/5 pt-3 text-xs">
          <div className="flex items-center gap-3">
            <Metric label="xG" value={`${card.expected_home_goals.toFixed(1)}–${card.expected_away_goals.toFixed(1)}`} />
            <Metric
              label="Счёт"
              value={`${card.most_likely_score.home_goals}:${card.most_likely_score.away_goals}`}
            />
            <Metric label="ОЗ" value={pct(card.btts_yes)} />
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-1.5 w-1.5 rounded-full bg-brand-400" />
            <span className="font-semibold text-white tabular">{Math.round(card.confidence)}</span>
            <span className="text-slate-500">conf</span>
          </div>
        </div>
      </GlassCard>
    </Link>
  );
}

function TeamRow({
  crest,
  name,
  elo,
  prob,
  highlight,
}: {
  crest: React.ReactNode;
  name: string;
  elo: number | null;
  prob: number;
  highlight: boolean;
}) {
  return (
    <div className="flex items-center justify-between">
      <div className="flex min-w-0 items-center gap-3">
        {crest}
        <div className="min-w-0">
          <div className={`truncate text-sm font-semibold ${highlight ? "text-white" : "text-slate-300"}`}>
            {name}
          </div>
          {elo != null && <div className="text-[11px] text-slate-500 tabular">ELO {Math.round(elo)}</div>}
        </div>
      </div>
      <span className={`text-sm font-bold tabular ${highlight ? "text-brand-300" : "text-slate-400"}`}>
        {pct(prob)}
      </span>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center gap-1">
      <span className="text-slate-500">{label}</span>
      <span className="font-semibold text-slate-200 tabular">{value}</span>
    </div>
  );
}
