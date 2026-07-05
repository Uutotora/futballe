"use client";

import { AnimatedNumber, Badge, GlassCard } from "@/components/ui";
import { OUTCOME_COLOR, pct } from "@/lib/format";
import type { MatchPage } from "@/lib/types";

export function MonteCarloPanel({ data }: { data: MatchPage }) {
  const mc = data.prediction.monte_carlo;
  const rows = [
    { label: `${data.home.short_name}`, key: "home", color: OUTCOME_COLOR.home, o: mc.outcome.home, ci: mc.outcome_ci.home },
    { label: "Ничья", key: "draw", color: OUTCOME_COLOR.draw, o: mc.outcome.draw, ci: mc.outcome_ci.draw },
    { label: `${data.away.short_name}`, key: "away", color: OUTCOME_COLOR.away, o: mc.outcome.away, ci: mc.outcome_ci.away },
  ];

  return (
    <GlassCard glow="violet" className="p-6">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h3 className="text-lg font-bold text-white">Симуляция Монте-Карло</h3>
          <p className="text-xs text-slate-500">Gamma-Poisson с учётом неопределённости λ</p>
        </div>
        <Badge tone="violet">
          <AnimatedNumber value={mc.simulations} /> матчей
        </Badge>
      </div>

      <div className="space-y-3">
        {rows.map((r) => (
          <div key={r.key}>
            <div className="mb-1 flex items-center justify-between text-xs">
              <span className="font-medium text-slate-300">{r.label}</span>
              <span className="tabular text-slate-400">
                <span className="font-bold text-white">{pct(r.o, 1)}</span>{" "}
                <span className="text-slate-600">[{pct(r.ci.low, 1)}–{pct(r.ci.high, 1)}]</span>
              </span>
            </div>
            <div className="relative h-2.5 w-full rounded-full bg-white/[0.06]">
              <div
                className="absolute h-full rounded-full opacity-30"
                style={{ left: `${r.ci.low * 100}%`, width: `${(r.ci.high - r.ci.low) * 100}%`, background: r.color }}
              />
              <div
                className="absolute h-full rounded-full"
                style={{ width: `${r.o * 100}%`, background: r.color, opacity: 0.85 }}
              />
            </div>
          </div>
        ))}
      </div>

      <div className="mt-5 grid grid-cols-2 gap-3">
        <div className="rounded-xl border border-white/8 bg-white/[0.03] p-3">
          <div className="text-[10px] uppercase tracking-wide text-slate-500">Ожид. голы (симуляция)</div>
          <div className="mt-1 text-lg font-bold text-white tabular">
            {mc.expected_home_goals.toFixed(2)} : {mc.expected_away_goals.toFixed(2)}
          </div>
        </div>
        <div className="rounded-xl border border-white/8 bg-white/[0.03] p-3">
          <div className="text-[10px] uppercase tracking-wide text-slate-500">Обе забьют (ДИ)</div>
          <div className="mt-1 text-lg font-bold text-accent-400 tabular">
            {pct(mc.btts_yes.value)}{" "}
            <span className="text-xs font-normal text-slate-500">
              [{pct(mc.btts_yes.low)}–{pct(mc.btts_yes.high)}]
            </span>
          </div>
        </div>
      </div>

      <div className="mt-4">
        <div className="mb-2 text-xs font-semibold text-slate-400">Частые счета в симуляции</div>
        <div className="flex flex-wrap gap-1.5">
          {mc.top_scorelines.slice(0, 6).map((s) => (
            <span
              key={`${s.home_goals}-${s.away_goals}`}
              className="rounded-lg border border-white/8 bg-white/[0.03] px-2.5 py-1 text-xs tabular text-slate-300"
            >
              <span className="font-bold text-white">{s.home_goals}:{s.away_goals}</span>{" "}
              <span className="text-slate-500">{pct(s.probability)}</span>
            </span>
          ))}
        </div>
      </div>
    </GlassCard>
  );
}
