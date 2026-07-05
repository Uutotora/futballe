"use client";

import { motion } from "framer-motion";
import dynamic from "next/dynamic";
import Link from "next/link";

import { AnimatedNumber, Container } from "@/components/ui";
import type { PlatformStats } from "@/lib/types";

const HeroCanvas = dynamic(() => import("./HeroCanvas"), { ssr: false });

export function Hero({ stats }: { stats?: PlatformStats }) {
  return (
    <section className="relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0 grid-lines opacity-[0.5]" />
      <div className="pointer-events-none absolute right-0 top-0 h-[720px] w-[720px] max-w-[90vw] opacity-90">
        <HeroCanvas />
      </div>
      <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-ink-950 via-transparent to-transparent" />

      <Container className="relative">
        <div className="grid min-h-[86vh] items-center gap-10 py-20 lg:grid-cols-[1.05fr_0.95fr]">
          <div className="max-w-2xl">
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="mb-6 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3.5 py-1.5 text-xs font-medium text-slate-300 backdrop-blur"
            >
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full animate-pulse-ring rounded-full bg-brand-400" />
                <span className="relative inline-flex h-2 w-2 rounded-full bg-brand-400" />
              </span>
              Предиктивная футбольная аналитика на базе ML
            </motion.div>

            <motion.h1
              initial={{ opacity: 0, y: 22 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7, delay: 0.05 }}
              className="text-balance text-5xl font-bold leading-[1.03] tracking-tight text-white sm:text-6xl lg:text-7xl"
            >
              Каждый матч — как{" "}
              <span className="text-brand-gradient">распределение вероятностей</span>.
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 22 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7, delay: 0.15 }}
              className="mt-6 max-w-xl text-lg leading-relaxed text-slate-400"
            >
              Poisson · Dixon-Coles, ELO, стекинг-ансамбль и симуляция{" "}
              <span className="font-semibold text-slate-200">100 000 матчей</span> Монте-Карло.
              Вероятности исходов, ожидаемые голы и разбор факторов — а не обещание точного счёта.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 22 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7, delay: 0.25 }}
              className="mt-9 flex flex-wrap items-center gap-3"
            >
              <Link
                href="/matches"
                className="group relative inline-flex items-center gap-2 rounded-xl bg-brand-gradient px-6 py-3.5 text-sm font-semibold text-ink-950 shadow-glow transition hover:scale-[1.02] active:scale-95"
              >
                Смотреть матчи
                <svg className="h-4 w-4 transition group-hover:translate-x-0.5" viewBox="0 0 24 24" fill="none">
                  <path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </Link>
              <a
                href="#dashboard"
                className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-6 py-3.5 text-sm font-semibold text-white backdrop-blur transition hover:border-white/20 hover:bg-white/10"
              >
                Живой дашборд
              </a>
            </motion.div>

            {stats && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.8, delay: 0.4 }}
                className="mt-12 grid max-w-lg grid-cols-3 gap-6"
              >
                <HeroStat value={stats.monte_carlo_per_match} label="симуляций / матч" />
                <HeroStat value={stats.matches_analyzed} label="матчей в модели" />
                <HeroStat value={stats.models} label="ML-моделей" />
              </motion.div>
            )}
          </div>
          <div className="hidden lg:block" />
        </div>
      </Container>
    </section>
  );
}

function HeroStat({ value, label }: { value: number; label: string }) {
  return (
    <div>
      <div className="text-2xl font-bold text-white sm:text-3xl">
        <AnimatedNumber value={value} />
      </div>
      <div className="mt-1 text-xs text-slate-500">{label}</div>
    </div>
  );
}
