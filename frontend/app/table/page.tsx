"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { TeamCrest } from "@/components/TeamCrest";
import { Container, GlassCard, Reveal, SectionHeading, Skeleton } from "@/components/ui";
import { cn } from "@/lib/format";
import { useLeagues, useStandings } from "@/lib/queries";

export default function TablePage() {
  const { data: leagues } = useLeagues();
  const [league, setLeague] = useState<string>("");

  useEffect(() => {
    if (!league && leagues?.length) setLeague(leagues[0].id);
  }, [leagues, league]);

  const { data: rows, isLoading } = useStandings(league || undefined);
  const teamCount = rows?.length ?? 20;

  return (
    <Container className="pt-28">
      <Reveal>
        <SectionHeading
          eyebrow="Таблицы"
          title="Турнирные таблицы"
          subtitle="Позиции с фактическими и ожидаемыми показателями (xG / xGA) за сезон."
        />
      </Reveal>

      <div className="mb-6 flex flex-wrap gap-2">
        {leagues?.map((l) => (
          <button
            key={l.id}
            onClick={() => setLeague(l.id)}
            className={cn(
              "rounded-full border px-4 py-1.5 text-sm font-medium transition",
              league === l.id
                ? "border-brand-400/40 bg-brand-400/10 text-brand-200"
                : "border-white/10 bg-white/[0.03] text-slate-400 hover:text-white",
            )}
          >
            {l.name}
          </button>
        ))}
      </div>

      <Reveal>
        <GlassCard className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-sm">
              <thead>
                <tr className="border-b border-white/8 text-left text-[11px] uppercase tracking-wide text-slate-500">
                  <th className="px-4 py-3 font-medium">#</th>
                  <th className="px-2 py-3 font-medium">Команда</th>
                  <th className="px-2 py-3 text-center font-medium">И</th>
                  <th className="px-2 py-3 text-center font-medium">В</th>
                  <th className="px-2 py-3 text-center font-medium">Н</th>
                  <th className="px-2 py-3 text-center font-medium">П</th>
                  <th className="px-2 py-3 text-center font-medium">ГЗ</th>
                  <th className="px-2 py-3 text-center font-medium">ГП</th>
                  <th className="px-2 py-3 text-center font-medium">РГ</th>
                  <th className="px-2 py-3 text-center font-medium text-brand-300">xG</th>
                  <th className="px-2 py-3 text-center font-medium text-accent-400">xGA</th>
                  <th className="px-4 py-3 text-center font-medium">Очки</th>
                </tr>
              </thead>
              <tbody>
                {isLoading || !rows
                  ? Array.from({ length: 16 }).map((_, i) => (
                      <tr key={i}>
                        <td colSpan={12} className="px-4 py-2">
                          <Skeleton className="h-8" />
                        </td>
                      </tr>
                    ))
                  : rows.map((r) => {
                      const zone =
                        r.position <= 4
                          ? "border-l-2 border-brand-400"
                          : r.position > teamCount - 3
                            ? "border-l-2 border-loss"
                            : "border-l-2 border-transparent";
                      return (
                        <tr
                          key={r.team.id}
                          className={cn("group border-b border-white/5 transition hover:bg-white/[0.03]", zone)}
                        >
                          <td className="px-4 py-2.5 font-semibold text-slate-400 tabular">{r.position}</td>
                          <td className="px-2 py-2.5">
                            <Link href="/matches" className="flex items-center gap-2.5">
                              <TeamCrest team={r.team} size={28} />
                              <span className="font-medium text-white group-hover:text-brand-200">{r.team.name}</span>
                            </Link>
                          </td>
                          <Cell>{r.played}</Cell>
                          <Cell className="text-win">{r.won}</Cell>
                          <Cell className="text-draw">{r.drawn}</Cell>
                          <Cell className="text-loss">{r.lost}</Cell>
                          <Cell>{r.gf}</Cell>
                          <Cell>{r.ga}</Cell>
                          <Cell className={r.gd > 0 ? "text-win" : r.gd < 0 ? "text-loss" : ""}>
                            {r.gd > 0 ? `+${r.gd}` : r.gd}
                          </Cell>
                          <Cell className="text-brand-300">{r.xg.toFixed(1)}</Cell>
                          <Cell className="text-accent-400">{r.xga.toFixed(1)}</Cell>
                          <td className="px-4 py-2.5 text-center text-base font-bold text-white tabular">{r.points}</td>
                        </tr>
                      );
                    })}
              </tbody>
            </table>
          </div>
        </GlassCard>
      </Reveal>
      <div className="mt-4 flex gap-6 px-1 text-xs text-slate-500">
        <span className="flex items-center gap-2"><span className="h-3 w-0.5 bg-brand-400" /> Еврокубковая зона</span>
        <span className="flex items-center gap-2"><span className="h-3 w-0.5 bg-loss" /> Зона вылета</span>
      </div>
    </Container>
  );
}

function Cell({ children, className }: { children: React.ReactNode; className?: string }) {
  return <td className={cn("px-2 py-2.5 text-center text-slate-300 tabular", className)}>{children}</td>;
}
