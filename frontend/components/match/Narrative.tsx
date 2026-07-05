"use client";

import { motion } from "framer-motion";

import { GlassCard } from "@/components/ui";
import type { Prediction } from "@/lib/types";

export function Narrative({ prediction }: { prediction: Prediction }) {
  return (
    <GlassCard glow="brand" className="relative overflow-hidden p-6">
      <div className="pointer-events-none absolute -right-16 -top-16 h-48 w-48 rounded-full bg-brand-400/10 blur-3xl" />
      <div className="relative">
        <div className="mb-4 flex items-center gap-2.5">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-gradient text-ink-950">
            <svg viewBox="0 0 24 24" fill="none" className="h-4 w-4">
              <path d="M12 3l2.2 5.5L20 10l-5.8 1.5L12 17l-2.2-5.5L4 10l5.8-1.5L12 3z" fill="currentColor" />
            </svg>
          </span>
          <div>
            <h3 className="text-lg font-bold text-white">AI-разбор матча</h3>
            <p className="text-[11px] text-slate-500">Автоматическое объяснение прогноза</p>
          </div>
        </div>
        <ul className="space-y-3">
          {prediction.narrative.map((line, i) => (
            <motion.li
              key={i}
              initial={{ opacity: 0, x: -8 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: i * 0.08 }}
              className="flex gap-3 text-sm leading-relaxed text-slate-300"
            >
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-brand-400" />
              {line}
            </motion.li>
          ))}
        </ul>
        <p className="mt-5 rounded-xl border border-amber-500/15 bg-amber-500/[0.05] px-3 py-2 text-[11px] leading-relaxed text-amber-200/80">
          ⚠️ Это вероятностная модель, а не гарантия. Показатели — распределения и доверительные
          интервалы; исход остаётся случайным.
        </p>
      </div>
    </GlassCard>
  );
}
