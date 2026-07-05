"use client";

import { motion } from "framer-motion";

import { GlassCard } from "@/components/ui";
import { OUTCOME_COLOR, pct } from "@/lib/format";
import type { MatchPage } from "@/lib/types";

export function MarketsPanel({ data }: { data: MatchPage }) {
  const { prediction: p, home, away } = data;
  const ci = p.outcome_ci;
  const outcomes = [
    { key: "home", label: `${home.short_name} (П1)`, prob: p.outcome.home, color: OUTCOME_COLOR.home, iv: ci.home },
    { key: "draw", label: "Ничья (X)", prob: p.outcome.draw, color: OUTCOME_COLOR.draw, iv: ci.draw },
    { key: "away", label: `${away.short_name} (П2)`, prob: p.outcome.away, color: OUTCOME_COLOR.away, iv: ci.away },
  ];

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Рынки и вероятности</h3>
      <p className="mb-5 text-xs text-slate-500">
        Точечные оценки с 95% доверительными интервалами из симуляции Монте-Карло.
      </p>

      <div className="grid gap-3 sm:grid-cols-3">
        {outcomes.map((o) => (
          <div key={o.key} className="rounded-2xl border border-white/8 bg-white/[0.03] p-4">
            <div className="mb-2 flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">{o.label}</span>
              <span className="text-lg font-bold tabular" style={{ color: o.color }}>
                {pct(o.prob, 1)}
              </span>
            </div>
            <CiBar iv={o.iv} color={o.color} />
            <div className="mt-1.5 text-[10px] text-slate-500 tabular">
              95% ДИ: {pct(o.iv.low, 1)} – {pct(o.iv.high, 1)}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 grid gap-6 sm:grid-cols-2">
        <div>
          <div className="mb-3 text-sm font-semibold text-white">Тоталы</div>
          <div className="space-y-3">
            {p.totals.map((t) => (
              <div key={t.line}>
                <div className="mb-1 flex justify-between text-xs">
                  <span className="text-slate-400">Тотал {t.line}</span>
                  <span className="tabular">
                    <span className="font-semibold text-brand-300">Б {pct(t.over)}</span>
                    <span className="mx-1.5 text-slate-600">·</span>
                    <span className="text-slate-400">М {pct(t.under)}</span>
                  </span>
                </div>
                <SplitBar left={t.over} leftColor="#2dd4bf" />
              </div>
            ))}
          </div>
        </div>

        <div>
          <div className="mb-3 text-sm font-semibold text-white">Обе забьют · Голы</div>
          <div className="space-y-3">
            <div>
              <div className="mb-1 flex justify-between text-xs">
                <span className="text-slate-400">Обе забьют</span>
                <span className="tabular">
                  <span className="font-semibold text-accent-400">Да {pct(p.btts_yes)}</span>
                  <span className="mx-1.5 text-slate-600">·</span>
                  <span className="text-slate-400">Нет {pct(p.btts_no)}</span>
                </span>
              </div>
              <SplitBar left={p.btts_yes} leftColor="#8b5cf6" />
            </div>
            <div className="rounded-xl border border-white/8 bg-white/[0.03] p-3">
              <div className="text-xs text-slate-400">Ожидаемые голы (xG)</div>
              <div className="mt-1 flex items-baseline gap-2">
                <span className="text-2xl font-bold text-white tabular">{p.expected_home_goals.toFixed(2)}</span>
                <span className="text-slate-600">:</span>
                <span className="text-2xl font-bold text-white tabular">{p.expected_away_goals.toFixed(2)}</span>
                <span className="ml-auto text-xs text-slate-500">
                  всего {(p.expected_home_goals + p.expected_away_goals).toFixed(2)}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-6">
        <div className="mb-3 text-sm font-semibold text-white">Наиболее вероятные счета</div>
        <div className="flex flex-wrap gap-2">
          {p.top_scorelines.slice(0, 8).map((s, i) => (
            <div
              key={`${s.home_goals}-${s.away_goals}`}
              className={`rounded-xl border px-3 py-2 text-center ${
                i === 0 ? "border-brand-400/40 bg-brand-400/10" : "border-white/8 bg-white/[0.03]"
              }`}
            >
              <div className={`text-base font-bold tabular ${i === 0 ? "text-brand-200" : "text-white"}`}>
                {s.home_goals}:{s.away_goals}
              </div>
              <div className="text-[10px] text-slate-500 tabular">{pct(s.probability, 1)}</div>
            </div>
          ))}
        </div>
      </div>
    </GlassCard>
  );
}

function CiBar({ iv, color }: { iv: { value: number; low: number; high: number }; color: string }) {
  return (
    <div className="relative h-1.5 w-full rounded-full bg-white/[0.06]">
      <div
        className="absolute h-full rounded-full opacity-40"
        style={{ left: `${iv.low * 100}%`, width: `${(iv.high - iv.low) * 100}%`, background: color }}
      />
      <motion.div
        className="absolute top-1/2 h-3 w-1 -translate-y-1/2 rounded-full"
        style={{ background: color, left: `${iv.value * 100}%` }}
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
      />
    </div>
  );
}

function SplitBar({ left, leftColor }: { left: number; leftColor: string }) {
  return (
    <div className="flex h-2 w-full overflow-hidden rounded-full bg-white/[0.06]">
      <motion.div
        initial={{ width: 0 }}
        whileInView={{ width: `${left * 100}%` }}
        viewport={{ once: true }}
        transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1] }}
        style={{ background: leftColor }}
      />
    </div>
  );
}
