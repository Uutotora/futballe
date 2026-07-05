"use client";

import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis } from "recharts";

import { GlassCard } from "@/components/ui";
import type { MatchPage } from "@/lib/types";

export function GoalsDistribution({ data }: { data: MatchPage }) {
  const dist = data.prediction.total_goals_distribution;
  const chartData = dist.map((p, k) => ({ goals: k === dist.length - 1 ? `${k}+` : `${k}`, prob: p }));
  const maxIdx = dist.indexOf(Math.max(...dist));
  const expTotal = data.prediction.expected_home_goals + data.prediction.expected_away_goals;

  return (
    <GlassCard className="p-6">
      <div className="mb-4 flex items-end justify-between">
        <div>
          <h3 className="text-lg font-bold text-white">Распределение тотала</h3>
          <p className="text-xs text-slate-500">Вероятность каждого суммарного числа голов</p>
        </div>
        <div className="text-right">
          <div className="text-2xl font-bold text-brand-300 tabular">{expTotal.toFixed(2)}</div>
          <div className="text-[10px] uppercase tracking-wide text-slate-500">ожид. тотал</div>
        </div>
      </div>
      <div className="h-48">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} margin={{ top: 8, right: 4, left: 4, bottom: 0 }}>
            <XAxis
              dataKey="goals"
              tick={{ fill: "#64748b", fontSize: 12 }}
              axisLine={{ stroke: "rgba(255,255,255,0.08)" }}
              tickLine={false}
            />
            <Tooltip
              cursor={{ fill: "rgba(255,255,255,0.03)" }}
              contentStyle={{
                background: "rgba(11,15,24,0.95)",
                border: "1px solid rgba(255,255,255,0.1)",
                borderRadius: 12,
                fontSize: 12,
              }}
              labelStyle={{ color: "#e2e8f0" }}
              formatter={(v: number) => [`${(v * 100).toFixed(1)}%`, "Вероятность"]}
              labelFormatter={(l) => `${l} голов`}
            />
            <Bar dataKey="prob" radius={[6, 6, 0, 0]}>
              {chartData.map((_, i) => (
                <Cell key={i} fill={i === maxIdx ? "#2dd4bf" : "rgba(45,212,191,0.32)"} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </GlassCard>
  );
}
