"use client";

import { motion } from "framer-motion";

import { ConfidenceGauge } from "@/components/ConfidenceGauge";
import { ProbabilityBar } from "@/components/ProbabilityBar";
import { TeamCrest } from "@/components/TeamCrest";
import { FormPips } from "@/components/match/FormPips";
import { Badge } from "@/components/ui";
import {
  IMPORTANCE_LABEL,
  WEATHER_ICON,
  WEATHER_LABEL,
  kickoffLabel,
} from "@/lib/format";
import type { MatchPage } from "@/lib/types";

export function MatchHeader({ data }: { data: MatchPage }) {
  const { fixture: f, prediction: p, home, away } = data;
  const ko = kickoffLabel(f.kickoff);
  const meta = [
    { label: "Стадион", value: `${f.venue.name}` },
    { label: "Вместимость", value: f.venue.capacity.toLocaleString("ru-RU") },
    { label: "Погода", value: `${WEATHER_ICON[f.weather.type] ?? ""} ${WEATHER_LABEL[f.weather.type] ?? f.weather.type}, ${Math.round(f.weather.temperature_c)}°` },
    { label: "Судья", value: f.referee },
    { label: "Отдых", value: `${f.home_rest_days}д / ${f.away_rest_days}д` },
  ];

  return (
    <div className="glass relative overflow-hidden rounded-4xl p-6 sm:p-9">
      <div className="pointer-events-none absolute inset-0 grid-lines opacity-30" />
      <div
        className="pointer-events-none absolute -left-24 -top-24 h-72 w-72 rounded-full opacity-20 blur-3xl"
        style={{ background: home.primary_color }}
      />
      <div
        className="pointer-events-none absolute -bottom-24 -right-24 h-72 w-72 rounded-full opacity-20 blur-3xl"
        style={{ background: away.primary_color }}
      />

      <div className="relative">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Badge tone="violet">{f.league_name}</Badge>
            {f.importance !== "normal" && <Badge tone="brand">{IMPORTANCE_LABEL[f.importance]}</Badge>}
          </div>
          <span className="text-sm text-slate-400">
            {ko.day} · {ko.time}
            {ko.rel && <span className="ml-2 text-brand-300">({ko.rel})</span>}
          </span>
        </div>

        <div className="grid items-center gap-6 lg:grid-cols-[1fr_auto_1fr]">
          <TeamSide
            crest={<TeamCrest team={home} size={72} />}
            name={home.name}
            elo={home.elo}
            position={data.home_position}
            form={home.form.results}
            prob={p.outcome.home}
            label="П1"
          />

          <div className="flex flex-col items-center gap-4">
            <motion.div
              initial={{ scale: 0.85, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
              className="text-center"
            >
              <div className="text-[11px] uppercase tracking-widest text-slate-500">Прогноз счёта</div>
              <div className="text-5xl font-bold text-white tabular">
                {p.most_likely_score.home_goals}
                <span className="mx-2 text-slate-600">:</span>
                {p.most_likely_score.away_goals}
              </div>
              <div className="text-xs text-slate-500">
                xG {p.expected_home_goals.toFixed(2)} – {p.expected_away_goals.toFixed(2)}
              </div>
            </motion.div>
            <ConfidenceGauge value={p.confidence} size={112} />
          </div>

          <TeamSide
            crest={<TeamCrest team={away} size={72} />}
            name={away.name}
            elo={away.elo}
            position={data.away_position}
            form={away.form.results}
            prob={p.outcome.away}
            label="П2"
            right
          />
        </div>

        <div className="mx-auto mt-8 max-w-2xl">
          <ProbabilityBar
            outcome={p.outcome}
            labels={{ home: home.short_name, away: away.short_name }}
          />
        </div>

        <div className="mt-8 grid grid-cols-2 gap-4 border-t border-white/5 pt-6 sm:grid-cols-3 lg:grid-cols-5">
          {meta.map((m) => (
            <div key={m.label}>
              <div className="text-[10px] uppercase tracking-wide text-slate-500">{m.label}</div>
              <div className="mt-0.5 truncate text-sm font-medium text-slate-200">{m.value}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function TeamSide({
  crest,
  name,
  elo,
  position,
  form,
  prob,
  label,
  right,
}: {
  crest: React.ReactNode;
  name: string;
  elo: number | null;
  position: number | null;
  form: string;
  prob: number;
  label: string;
  right?: boolean;
}) {
  return (
    <div className={`flex flex-col items-center gap-3 ${right ? "lg:items-end" : "lg:items-start"}`}>
      <div className={`flex items-center gap-4 ${right ? "lg:flex-row-reverse" : ""}`}>
        {crest}
        <div className={right ? "text-right" : ""}>
          <div className="text-xl font-bold text-white">{name}</div>
          <div className="mt-0.5 text-xs text-slate-500 tabular">
            {elo != null && `ELO ${Math.round(elo)}`}
            {position != null && ` · ${position} место`}
          </div>
        </div>
      </div>
      <div className={`flex items-center gap-3 ${right ? "lg:flex-row-reverse" : ""}`}>
        <FormPips results={form} />
        <div className="text-2xl font-bold text-brand-300 tabular">{Math.round(prob * 100)}%</div>
      </div>
    </div>
  );
}
