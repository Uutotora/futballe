"use client";

import { motion } from "framer-motion";

import { OUTCOME_COLOR, pct } from "@/lib/format";
import type { Outcome } from "@/lib/types";

// Tri-segment 1X2 probability bar — the product's signature market visual.
export function ProbabilityBar({
  outcome,
  labels,
  compact = false,
}: {
  outcome: Outcome;
  labels?: { home: string; away: string };
  compact?: boolean;
}) {
  const segments = [
    { key: "home", value: outcome.home, color: OUTCOME_COLOR.home, label: labels?.home ?? "П1" },
    { key: "draw", value: outcome.draw, color: OUTCOME_COLOR.draw, label: "Х" },
    { key: "away", value: outcome.away, color: OUTCOME_COLOR.away, label: labels?.away ?? "П2" },
  ];
  return (
    <div className="w-full">
      <div
        className={`flex w-full overflow-hidden rounded-full bg-white/5 ${
          compact ? "h-2" : "h-3"
        }`}
      >
        {segments.map((s, i) => (
          <motion.div
            key={s.key}
            initial={{ width: 0 }}
            whileInView={{ width: `${s.value * 100}%` }}
            viewport={{ once: true }}
            transition={{ duration: 0.9, delay: i * 0.08, ease: [0.16, 1, 0.3, 1] }}
            style={{ background: s.color }}
            className="h-full"
          />
        ))}
      </div>
      {!compact && (
        <div className="mt-2 flex justify-between text-xs">
          {segments.map((s) => (
            <div key={s.key} className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full" style={{ background: s.color }} />
              <span className="text-slate-400">{s.label}</span>
              <span className="font-semibold text-white tabular">{pct(s.value)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
