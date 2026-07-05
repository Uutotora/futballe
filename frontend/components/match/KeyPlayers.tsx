"use client";

import { motion } from "framer-motion";

import { GlassCard, Meter } from "@/components/ui";
import { POSITION_LABEL } from "@/lib/format";
import type { MatchPage, Player, TeamDetail } from "@/lib/types";

export function KeyPlayers({ data }: { data: MatchPage }) {
  const { prediction: p, home, away } = data;
  const teamColor = (id: string) => (id === home.id ? home.primary_color : away.primary_color);
  const teamShort = (id: string) => (id === home.id ? home.short_name : away.short_name);

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Ключевые игроки</h3>
      <p className="mb-5 text-xs text-slate-500">Наиболее опасные исполнители и потери составов</p>

      <div className="space-y-2.5">
        {p.danger_players.map((d, i) => (
          <motion.div
            key={d.id}
            initial={{ opacity: 0, x: -8 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: i * 0.05 }}
            className="flex items-center gap-3 rounded-xl border border-white/8 bg-white/[0.02] p-2.5"
          >
            <span className="w-4 text-center text-xs font-bold text-slate-500 tabular">{i + 1}</span>
            <span className="h-8 w-1 rounded-full" style={{ background: teamColor(d.team_id) }} />
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2">
                <span className="truncate text-sm font-semibold text-white">{d.name}</span>
                <span className="rounded bg-white/5 px-1.5 py-0.5 text-[9px] font-medium text-slate-400">
                  {teamShort(d.team_id)}
                </span>
              </div>
              <div className="mt-1 flex items-center gap-2">
                <Meter value={d.threat / 100} className="max-w-[120px]" />
                <span className="text-[10px] text-slate-500 tabular">
                  xGI/90 {d.xgi_per_90.toFixed(2)} · {d.goals}г {d.assists}п
                </span>
              </div>
            </div>
            <div className="text-right">
              <div className="text-lg font-bold text-brand-300 tabular">{d.threat.toFixed(0)}</div>
              <div className="text-[9px] uppercase text-slate-500">угроза</div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="mt-6 grid gap-4 border-t border-white/5 pt-5 sm:grid-cols-2">
        <Absences team={home} />
        <Absences team={away} />
      </div>
    </GlassCard>
  );
}

function Absences({ team }: { team: TeamDetail }) {
  return (
    <div>
      <div className="mb-2 flex items-center gap-2 text-xs font-semibold text-slate-400">
        <span className="h-2 w-2 rounded-full" style={{ background: team.primary_color }} />
        {team.short_name} — вне игры
      </div>
      {team.key_absences.length === 0 ? (
        <p className="text-xs text-slate-500">Состав без потерь ✓</p>
      ) : (
        <div className="space-y-1.5">
          {team.key_absences.map((pl: Player) => (
            <div key={pl.id} className="flex items-center gap-2 text-xs">
              <span className="text-loss">✕</span>
              <span className="truncate font-medium text-slate-300">{pl.name}</span>
              <span className="text-slate-600">{POSITION_LABEL[pl.position]}</span>
              <span className="ml-auto text-[10px] text-loss/80">{pl.unavailable_reason}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
