"use client";

import { useMemo, useState } from "react";

import { FixtureCard } from "@/components/FixtureCard";
import { Container, Reveal, SectionHeading, Skeleton } from "@/components/ui";
import { cn } from "@/lib/format";
import { useFixtures, useLeagues } from "@/lib/queries";

export default function MatchesPage() {
  const { data: fixtures, isLoading } = useFixtures();
  const { data: leagues } = useLeagues();
  const [league, setLeague] = useState<string>("all");
  const [sort, setSort] = useState<"confidence" | "kickoff">("confidence");

  const filtered = useMemo(() => {
    let list = fixtures ?? [];
    if (league !== "all") list = list.filter((c) => c.fixture.league_id === league);
    list = [...list].sort((a, b) =>
      sort === "confidence"
        ? b.confidence - a.confidence
        : +new Date(a.fixture.kickoff) - +new Date(b.fixture.kickoff),
    );
    return list;
  }, [fixtures, league, sort]);

  return (
    <Container className="pt-28">
      <Reveal>
        <SectionHeading
          eyebrow="Матчи"
          title="Все матчи с AI-прогнозом"
          subtitle="Каждая карточка — полная вероятностная раскладка. Нажмите, чтобы открыть глубокий разбор."
        />
      </Reveal>

      <div className="mb-8 flex flex-wrap items-center gap-2">
        <Chip active={league === "all"} onClick={() => setLeague("all")}>
          Все лиги
        </Chip>
        {leagues?.map((l) => (
          <Chip key={l.id} active={league === l.id} onClick={() => setLeague(l.id)}>
            {l.name}
          </Chip>
        ))}
        <div className="ml-auto flex items-center gap-2">
          <span className="text-xs text-slate-500">Сортировка:</span>
          <Chip active={sort === "confidence"} onClick={() => setSort("confidence")}>
            Уверенность
          </Chip>
          <Chip active={sort === "kickoff"} onClick={() => setSort("kickoff")}>
            Время
          </Chip>
        </div>
      </div>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {isLoading || !fixtures
          ? Array.from({ length: 9 }).map((_, i) => <Skeleton key={i} className="h-56" />)
          : filtered.map((c, i) => (
              <Reveal key={c.fixture.id} delay={Math.min(i * 0.03, 0.3)}>
                <FixtureCard card={c} />
              </Reveal>
            ))}
      </div>
      {!isLoading && filtered.length === 0 && (
        <p className="py-16 text-center text-slate-500">Нет матчей в выбранной лиге.</p>
      )}
    </Container>
  );
}

function Chip({ active, onClick, children }: { active: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      onClick={onClick}
      className={cn(
        "rounded-full border px-4 py-1.5 text-sm font-medium transition",
        active
          ? "border-brand-400/40 bg-brand-400/10 text-brand-200"
          : "border-white/10 bg-white/[0.03] text-slate-400 hover:border-white/20 hover:text-white",
      )}
    >
      {children}
    </button>
  );
}
