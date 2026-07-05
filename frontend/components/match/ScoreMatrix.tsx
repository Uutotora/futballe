"use client";

import { scaleLinear } from "d3-scale";
import { motion } from "framer-motion";

import { GlassCard } from "@/components/ui";
import type { MatchPage } from "@/lib/types";

// Correct-score probability heatmap. Rows = home goals, cols = away goals.
export function ScoreMatrix({ data }: { data: MatchPage }) {
  const m = data.prediction.score_matrix;
  const size = m.length;
  const flat = m.flat();
  const max = Math.max(...flat);
  const intensity = scaleLinear<number>().domain([0, max]).range([0, 1]).clamp(true);

  const color = (v: number) => {
    const t = Math.sqrt(intensity(v));
    // dark -> teal -> violet ramp
    if (t < 0.6) {
      const a = 0.05 + (t / 0.6) * 0.75;
      return `rgba(45,212,191,${a})`;
    }
    const k = (t - 0.6) / 0.4;
    const r = Math.round(45 + k * (139 - 45));
    const g = Math.round(212 + k * (92 - 212));
    const b = Math.round(191 + k * (246 - 191));
    return `rgb(${r},${g},${b})`;
  };

  let best = { i: 0, j: 0, v: -1 };
  m.forEach((row, i) => row.forEach((v, j) => { if (v > best.v) best = { i, j, v }; }));

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Матрица точных счетов</h3>
      <p className="mb-5 text-xs text-slate-500">
        P(голы {data.home.short_name} = i, голы {data.away.short_name} = j). Ярче — вероятнее.
      </p>
      <div className="overflow-x-auto">
        <div className="inline-block">
          <div className="flex">
            <div className="w-8" />
            {Array.from({ length: size }).map((_, j) => (
              <div key={j} className="w-11 pb-1 text-center text-[11px] font-semibold text-slate-500 tabular">
                {j}
              </div>
            ))}
          </div>
          {m.map((row, i) => (
            <div key={i} className="flex items-center">
              <div className="w-8 pr-1 text-right text-[11px] font-semibold text-slate-500 tabular">{i}</div>
              {row.map((v, j) => {
                const isBest = i === best.i && j === best.j;
                return (
                  <motion.div
                    key={j}
                    initial={{ opacity: 0, scale: 0.6 }}
                    whileInView={{ opacity: 1, scale: 1 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.35, delay: (i + j) * 0.015 }}
                    title={`${i}:${j} — ${(v * 100).toFixed(1)}%`}
                    className={`m-0.5 flex h-10 w-10 items-center justify-center rounded-lg text-[10px] font-semibold tabular ${
                      isBest ? "ring-2 ring-white" : ""
                    }`}
                    style={{ background: color(v), color: intensity(v) > 0.5 ? "#05070b" : "#94a3b8" }}
                  >
                    {v >= 0.03 ? (v * 100).toFixed(0) : ""}
                  </motion.div>
                );
              })}
            </div>
          ))}
        </div>
      </div>
      <div className="mt-4 flex items-center gap-3 text-[11px] text-slate-500">
        <span>Реже</span>
        <div className="h-2 flex-1 rounded-full" style={{ background: "linear-gradient(90deg,rgba(45,212,191,0.1),#2dd4bf,#8b5cf6)" }} />
        <span>Чаще</span>
      </div>
    </GlassCard>
  );
}
