"use client";

import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
} from "recharts";

import { TeamCrest } from "@/components/TeamCrest";
import { GlassCard } from "@/components/ui";
import type { TeamDetail } from "@/lib/types";

const norm = (v: number, lo: number, hi: number) =>
  Math.max(0, Math.min(100, ((v - lo) / (hi - lo)) * 100));

export function TeamRadar({ home, away }: { home: TeamDetail; away: TeamDetail }) {
  const axes = [
    { key: "Атака", h: norm(home.attack_strength, 0.6, 1.5), a: norm(away.attack_strength, 0.6, 1.5) },
    { key: "Оборона", h: norm(home.defense_strength, 0.6, 1.5), a: norm(away.defense_strength, 0.6, 1.5) },
    { key: "Форма", h: norm(home.form.form_index, -1, 1), a: norm(away.form.form_index, -1, 1) },
    {
      key: "xG/матч",
      h: norm(home.form.xg_for / Math.max(home.form.played, 1), 0.5, 2.5),
      a: norm(away.form.xg_for / Math.max(away.form.played, 1), 0.5, 2.5),
    },
    { key: "Состав", h: norm(home.squad_value_m, 50, 1000), a: norm(away.squad_value_m, 50, 1000) },
    { key: "Дом", h: norm(home.home_advantage, 1.04, 1.2), a: norm(away.home_advantage, 1.04, 1.2) },
  ];

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Профиль команд</h3>
      <p className="mb-2 text-xs text-slate-500">Сила по ключевым осям (нормировано 0–100)</p>
      <div className="mb-2 flex items-center justify-center gap-6 text-xs">
        <span className="flex items-center gap-2">
          <TeamCrest team={home} size={20} />
          <span style={{ color: home.primary_color }} className="font-semibold">{home.short_name}</span>
        </span>
        <span className="flex items-center gap-2">
          <TeamCrest team={away} size={20} />
          <span style={{ color: away.primary_color }} className="font-semibold">{away.short_name}</span>
        </span>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={axes} outerRadius="72%">
            <PolarGrid stroke="rgba(255,255,255,0.08)" />
            <PolarAngleAxis dataKey="key" tick={{ fill: "#94a3b8", fontSize: 11 }} />
            <Radar name={home.short_name} dataKey="h" stroke={home.primary_color} fill={home.primary_color} fillOpacity={0.28} />
            <Radar name={away.short_name} dataKey="a" stroke={away.primary_color} fill={away.primary_color} fillOpacity={0.22} />
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </GlassCard>
  );
}
