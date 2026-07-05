"use client";

import { motion } from "framer-motion";

import { GlassCard } from "@/components/ui";
import type { MatchPage, PlayedMatch } from "@/lib/types";

function avgStats(matches: PlayedMatch[], teamId: string) {
  if (!matches.length) {
    return { goals: 0, xg: 0, shots: 0, possession: 50, corners: 0, pass_accuracy: 0 };
  }
  const acc = { goals: 0, xg: 0, shots: 0, possession: 0, corners: 0, pass_accuracy: 0 };
  for (const m of matches) {
    const s = m.home.id === teamId ? m.home_stats : m.away_stats;
    acc.goals += s.goals;
    acc.xg += s.xg;
    acc.shots += s.shots;
    acc.possession += s.possession;
    acc.corners += s.corners;
    acc.pass_accuracy += s.pass_accuracy;
  }
  const n = matches.length;
  return {
    goals: acc.goals / n,
    xg: acc.xg / n,
    shots: acc.shots / n,
    possession: acc.possession / n,
    corners: acc.corners / n,
    pass_accuracy: acc.pass_accuracy / n,
  };
}

export function StatComparison({ data }: { data: MatchPage }) {
  const h = avgStats(data.home_recent, data.home.id);
  const a = avgStats(data.away_recent, data.away.id);
  const rows = [
    { label: "Голы / матч", h: h.goals, a: a.goals, d: 1 },
    { label: "xG / матч", h: h.xg, a: a.xg, d: 2 },
    { label: "Удары / матч", h: h.shots, a: a.shots, d: 1 },
    { label: "Владение %", h: h.possession, a: a.possession, d: 0 },
    { label: "Угловые / матч", h: h.corners, a: a.corners, d: 1 },
    { label: "Точность передач %", h: h.pass_accuracy, a: a.pass_accuracy, d: 0 },
  ];

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Средние показатели формы</h3>
      <p className="mb-5 text-xs text-slate-500">По последним матчам каждой команды</p>
      <div className="space-y-4">
        {rows.map((r) => {
          const total = r.h + r.a || 1;
          const hp = (r.h / total) * 100;
          const homeLead = r.h >= r.a;
          return (
            <div key={r.label}>
              <div className="mb-1.5 flex items-center justify-between text-sm">
                <span className={`font-semibold tabular ${homeLead ? "text-white" : "text-slate-400"}`}>
                  {r.h.toFixed(r.d)}
                </span>
                <span className="text-xs text-slate-500">{r.label}</span>
                <span className={`font-semibold tabular ${!homeLead ? "text-white" : "text-slate-400"}`}>
                  {r.a.toFixed(r.d)}
                </span>
              </div>
              <div className="flex h-2 w-full gap-0.5 overflow-hidden rounded-full">
                <motion.div
                  initial={{ width: "50%" }}
                  whileInView={{ width: `${hp}%` }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
                  style={{ background: data.home.primary_color }}
                />
                <div className="flex-1" style={{ background: data.away.primary_color, opacity: 0.85 }} />
              </div>
            </div>
          );
        })}
      </div>
    </GlassCard>
  );
}
