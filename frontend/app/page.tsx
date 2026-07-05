"use client";

import Link from "next/link";

import { FixtureCard } from "@/components/FixtureCard";
import { Hero } from "@/components/Hero";
import { FormPips } from "@/components/match/FormPips";
import { TeamCrest } from "@/components/TeamCrest";
import {
  AnimatedNumber,
  Badge,
  Container,
  GlassCard,
  Reveal,
  SectionHeading,
  Skeleton,
} from "@/components/ui";
import { useOverview } from "@/lib/queries";
import type { FixtureCard as FixtureCardType, PlayedMatch, PlatformStats, TrendingTeam } from "@/lib/types";

export default function Home() {
  const { data, isLoading } = useOverview();

  return (
    <>
      <Hero stats={data?.stats} />
      <StatsBand stats={data?.stats} />

      <Container className="pt-16">
        <Reveal>
          <SectionHeading
            eyebrow="Матч дня"
            title="Ключевые матчи под микроскопом AI"
            subtitle="Топовые вывески и напряжённые пары — с полной вероятностной раскладкой."
            action={
              <Link href="/matches" className="text-sm font-medium text-brand-300 hover:text-brand-200">
                Все матчи →
              </Link>
            }
          />
        </Reveal>
        <div className="grid gap-5 md:grid-cols-2">
          {isLoading || !data
            ? Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-52" />)
            : data.featured.map((c, i) => (
                <Reveal key={c.fixture.id} delay={i * 0.05}>
                  <FeaturedCard card={c} />
                </Reveal>
              ))}
        </div>
      </Container>

      <Container className="pt-20">
        <Reveal>
          <SectionHeading
            eyebrow="Лучшие прогнозы"
            title="Самые уверенные оценки модели"
            subtitle="Отсортировано по индексу уверенности — согласованности моделей и решительности исхода."
          />
        </Reveal>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {isLoading || !data
            ? Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-56" />)
            : data.top_predictions.map((c, i) => (
                <Reveal key={c.fixture.id} delay={i * 0.04}>
                  <FixtureCard card={c} />
                </Reveal>
              ))}
        </div>
      </Container>

      <Container className="pt-20">
        <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
          <Reveal>
            <TrendingPanel teams={data?.trending} loading={isLoading} />
          </Reveal>
          <Reveal delay={0.08}>
            <RecentResultsPanel matches={data?.recent_results} loading={isLoading} />
          </Reveal>
        </div>
      </Container>

      <Methodology stats={data?.stats} />
    </>
  );
}

/* ------------------------------------------------------------- Stats band */
function StatsBand({ stats }: { stats?: PlatformStats }) {
  const items = [
    { label: "Лиг", value: stats?.leagues ?? 0 },
    { label: "Команд", value: stats?.teams ?? 0 },
    { label: "Игроков", value: stats?.players ?? 0 },
    { label: "Матчей проанализировано", value: stats?.matches_analyzed ?? 0 },
    { label: "Симуляций на матч", value: stats?.monte_carlo_per_match ?? 0 },
  ];
  return (
    <Container>
      <GlassCard className="grid grid-cols-2 gap-6 p-6 sm:grid-cols-3 lg:grid-cols-5">
        {items.map((it) => (
          <div key={it.label} className="text-center">
            <div className="text-2xl font-bold text-white sm:text-3xl">
              <AnimatedNumber value={it.value} />
            </div>
            <div className="mt-1 text-[11px] uppercase tracking-wide text-slate-500">{it.label}</div>
          </div>
        ))}
      </GlassCard>
    </Container>
  );
}

/* ------------------------------------------------------------ Featured card */
function FeaturedCard({ card }: { card: FixtureCardType }) {
  return (
    <Link href={`/match/${card.fixture.id}`}>
      <GlassCard hover glow="brand" className="relative overflow-hidden p-6">
        <div
          className="pointer-events-none absolute -right-16 -top-16 h-48 w-48 rounded-full opacity-20 blur-3xl"
          style={{ background: card.fixture.home.primary_color }}
        />
        <div className="mb-5 flex items-center justify-between">
          <Badge tone="violet">{card.fixture.league_name}</Badge>
          <span className="text-xs text-slate-500">Тур {card.fixture.matchday === 999 ? "—" : card.fixture.matchday}</span>
        </div>
        <div className="flex items-center justify-between">
          <TeamBlock crest={<TeamCrest team={card.fixture.home} size={56} />} name={card.fixture.home.name} prob={card.outcome.home} />
          <div className="px-3 text-center">
            <div className="text-2xl font-bold text-white tabular">
              {card.most_likely_score.home_goals}:{card.most_likely_score.away_goals}
            </div>
            <div className="mt-0.5 text-[10px] uppercase tracking-wide text-slate-500">прогноз счёта</div>
          </div>
          <TeamBlock crest={<TeamCrest team={card.fixture.away} size={56} />} name={card.fixture.away.name} prob={card.outcome.away} right />
        </div>
        <div className="mt-6 grid grid-cols-3 divide-x divide-white/5 text-center">
          <MiniStat label="П1" value={`${Math.round(card.outcome.home * 100)}%`} tone="#34d399" />
          <MiniStat label="Ничья" value={`${Math.round(card.outcome.draw * 100)}%`} tone="#fbbf24" />
          <MiniStat label="П2" value={`${Math.round(card.outcome.away * 100)}%`} tone="#fb7185" />
        </div>
      </GlassCard>
    </Link>
  );
}

function TeamBlock({ crest, name, prob, right }: { crest: React.ReactNode; name: string; prob: number; right?: boolean }) {
  return (
    <div className={`flex flex-1 flex-col items-center gap-2 ${right ? "" : ""}`}>
      {crest}
      <div className="text-center text-sm font-semibold text-white">{name}</div>
      <div className="text-xs text-slate-400 tabular">{Math.round(prob * 100)}%</div>
    </div>
  );
}

function MiniStat({ label, value, tone }: { label: string; value: string; tone: string }) {
  return (
    <div className="px-2">
      <div className="text-lg font-bold tabular" style={{ color: tone }}>
        {value}
      </div>
      <div className="text-[10px] uppercase tracking-wide text-slate-500">{label}</div>
    </div>
  );
}

/* --------------------------------------------------------- Trending panel */
function TrendingPanel({ teams, loading }: { teams?: TrendingTeam[]; loading: boolean }) {
  return (
    <GlassCard className="h-full p-6">
      <SectionHeading eyebrow="Тренды" title="В лучшей форме" />
      <div className="space-y-2">
        {loading || !teams
          ? Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-12" />)
          : teams.map((t, i) => (
              <Link
                key={t.team.id}
                href={`/matches`}
                className="flex items-center gap-3 rounded-xl border border-transparent px-2 py-2 transition hover:border-white/10 hover:bg-white/5"
              >
                <span className="w-5 text-center text-sm font-bold text-slate-500 tabular">{i + 1}</span>
                <TeamCrest team={t.team} size={34} />
                <div className="min-w-0 flex-1">
                  <div className="truncate text-sm font-semibold text-white">{t.team.name}</div>
                  <div className="text-[11px] text-slate-500">{t.league_name} · ELO {Math.round(t.elo)}</div>
                </div>
                <FormPips results={t.form.results} size={20} />
              </Link>
            ))}
      </div>
    </GlassCard>
  );
}

/* ----------------------------------------------------- Recent results panel */
function RecentResultsPanel({ matches, loading }: { matches?: PlayedMatch[]; loading: boolean }) {
  return (
    <GlassCard className="h-full p-6">
      <SectionHeading eyebrow="Результаты" title="Последние матчи" />
      <div className="space-y-1.5">
        {loading || !matches
          ? Array.from({ length: 8 }).map((_, i) => <Skeleton key={i} className="h-9" />)
          : matches.map((m) => (
              <div key={m.id} className="flex items-center gap-3 rounded-lg px-2 py-1.5 text-sm hover:bg-white/5">
                <span className={`w-16 truncate text-right ${m.result === "H" ? "font-semibold text-white" : "text-slate-400"}`}>
                  {m.home.short_name}
                </span>
                <span className="rounded-md bg-white/5 px-2 py-0.5 text-xs font-bold text-white tabular">
                  {m.home_stats.goals}:{m.away_stats.goals}
                </span>
                <span className={`w-16 truncate ${m.result === "A" ? "font-semibold text-white" : "text-slate-400"}`}>
                  {m.away.short_name}
                </span>
                <span className="ml-auto text-[11px] text-slate-600 tabular">
                  xG {m.home_stats.xg.toFixed(1)}–{m.away_stats.xg.toFixed(1)}
                </span>
              </div>
            ))}
      </div>
    </GlassCard>
  );
}

/* ------------------------------------------------------------ Methodology */
function Methodology({ stats }: { stats?: PlatformStats }) {
  const models = [
    { name: "ELO Rating", desc: "Динамическая сила команды из хронологии матчей", active: true },
    { name: "Poisson · Dixon-Coles", desc: "Матрица точных счетов с коррекцией низких счетов", active: true },
    { name: "Expected Goals (xG)", desc: "Качество моментов вместо сырых голов", active: true },
    { name: "Monte Carlo", desc: "100 000 симуляций → доверительные интервалы", active: true },
    { name: "Stacking Ensemble", desc: "Блендинг по log-loss на истории", active: true },
    { name: "Feature Engineering", desc: "Форма, отдых, травмы, погода, мотивация", active: true },
    { name: "Gradient Boosting", desc: "XGBoost · LightGBM · CatBoost (подключаемо)", active: false },
    { name: "Bayesian / NegBin", desc: "Учёт неопределённости параметров λ", active: true },
  ];
  return (
    <section id="dashboard" className="scroll-mt-20 pt-24">
      <Container>
        <Reveal>
          <GlassCard className="relative overflow-hidden p-8 sm:p-12">
            <div className="pointer-events-none absolute inset-0 grid-lines opacity-40" />
            <div className="pointer-events-none absolute -left-20 top-0 h-64 w-64 rounded-full bg-brand-400/10 blur-3xl" />
            <div className="pointer-events-none absolute -right-20 bottom-0 h-64 w-64 rounded-full bg-accent-500/10 blur-3xl" />
            <div className="relative">
              <SectionHeading
                eyebrow="AI Dashboard"
                title="Прозрачный ансамбль моделей"
                subtitle="Никаких чёрных ящиков: мы показываем каждую модель, её вес и вклад факторов. Прогноз — вероятностная оценка, а не гарантия."
              />
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {models.map((m) => (
                  <div key={m.name} className="rounded-2xl border border-white/8 bg-white/[0.03] p-4">
                    <div className="mb-2 flex items-center justify-between">
                      <span className="text-sm font-semibold text-white">{m.name}</span>
                      <span
                        className={`h-2 w-2 rounded-full ${m.active ? "bg-brand-400 shadow-[0_0_10px_rgba(45,212,191,0.9)]" : "bg-slate-600"}`}
                      />
                    </div>
                    <p className="text-xs leading-relaxed text-slate-400">{m.desc}</p>
                  </div>
                ))}
              </div>
              {stats && (
                <div className="mt-8 flex flex-wrap items-center gap-x-8 gap-y-3 border-t border-white/5 pt-6 text-sm text-slate-400">
                  <span>
                    <span className="font-bold text-white"><AnimatedNumber value={stats.monte_carlo_per_match} /></span> симуляций на матч
                  </span>
                  <span>
                    <span className="font-bold text-white"><AnimatedNumber value={stats.matches_analyzed} /></span> матчей в обучении
                  </span>
                  <span>
                    <span className="font-bold text-white"><AnimatedNumber value={stats.players} /></span> игроков в базе
                  </span>
                </div>
              )}
            </div>
          </GlassCard>
        </Reveal>
      </Container>
    </section>
  );
}
