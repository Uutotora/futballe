"use client";

import { GlassCard } from "@/components/ui";
import { kickoffLabel } from "@/lib/format";
import type { MatchPage, PlayedMatch } from "@/lib/types";

export function FormAndH2H({ data }: { data: MatchPage }) {
  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Форма и очные встречи</h3>
      <p className="mb-5 text-xs text-slate-500">Последние матчи команд и история противостояния</p>

      <div className="grid gap-6 md:grid-cols-2">
        <RecentList title={`${data.home.short_name} — последние`} matches={data.home_recent} focusId={data.home.id} />
        <RecentList title={`${data.away.short_name} — последние`} matches={data.away_recent} focusId={data.away.id} />
      </div>

      <div className="mt-6 border-t border-white/5 pt-5">
        <div className="mb-3 text-sm font-semibold text-white">Личные встречи (H2H)</div>
        {data.head_to_head.length === 0 ? (
          <p className="text-xs text-slate-500">Нет данных об очных матчах в выборке.</p>
        ) : (
          <div className="space-y-1.5">
            {data.head_to_head.map((m) => (
              <MatchRow key={m.id} m={m} />
            ))}
          </div>
        )}
      </div>
    </GlassCard>
  );
}

function RecentList({ title, matches, focusId }: { title: string; matches: PlayedMatch[]; focusId: string }) {
  return (
    <div>
      <div className="mb-2 text-xs font-semibold text-slate-400">{title}</div>
      <div className="space-y-1.5">
        {matches.map((m) => {
          const isHome = m.home.id === focusId;
          const my = isHome ? m.home_stats.goals : m.away_stats.goals;
          const opp = isHome ? m.away_stats.goals : m.home_stats.goals;
          const res = my > opp ? "W" : my === opp ? "D" : "L";
          const color = res === "W" ? "#34d399" : res === "D" ? "#fbbf24" : "#fb7185";
          const oppTeam = isHome ? m.away : m.home;
          return (
            <div key={m.id} className="flex items-center gap-2 text-xs">
              <span className="h-6 w-1 rounded-full" style={{ background: color }} />
              <span className={isHome ? "text-brand-300" : "text-slate-500"}>{isHome ? "дома" : "в гостях"}</span>
              <span className="truncate text-slate-300">{oppTeam.short_name}</span>
              <span className="ml-auto font-bold text-white tabular">{my}:{opp}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function MatchRow({ m }: { m: PlayedMatch }) {
  const ko = kickoffLabel(m.kickoff);
  return (
    <div className="flex items-center gap-3 rounded-lg px-2 py-1.5 text-sm hover:bg-white/[0.03]">
      <span className="w-20 truncate text-right text-slate-300">{m.home.short_name}</span>
      <span className="rounded-md bg-white/5 px-2 py-0.5 text-xs font-bold text-white tabular">
        {m.home_stats.goals}:{m.away_stats.goals}
      </span>
      <span className="w-20 truncate text-slate-300">{m.away.short_name}</span>
      <span className="ml-auto text-[11px] text-slate-600">{ko.day}</span>
    </div>
  );
}
