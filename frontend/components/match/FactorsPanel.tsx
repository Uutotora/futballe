"use client";

import { motion } from "framer-motion";

import { GlassCard } from "@/components/ui";
import type { Prediction } from "@/lib/types";

// Leave-one-out factor attribution: signed effect on P(home win), in pts.
export function FactorsPanel({ prediction }: { prediction: Prediction }) {
  const factors = prediction.factors;
  const maxAbs = Math.max(0.5, ...factors.map((f) => Math.abs(f.delta_home_win)));

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Разбор факторов</h3>
      <p className="mb-5 text-xs text-slate-500">
        Вклад каждого контекста в вероятность победы хозяев (метод leave-one-out).
      </p>
      <div className="space-y-3">
        {factors.map((f, i) => {
          const positive = f.delta_home_win >= 0;
          const w = (Math.abs(f.delta_home_win) / maxAbs) * 50;
          return (
            <div key={f.name}>
              <div className="mb-1 flex items-center justify-between">
                <span className="text-sm font-medium text-slate-200">{f.label}</span>
                <span
                  className="text-sm font-bold tabular"
                  style={{ color: positive ? "#34d399" : "#fb7185" }}
                >
                  {positive ? "+" : "−"}
                  {Math.abs(f.delta_home_win).toFixed(1)} п.п.
                </span>
              </div>
              <div className="relative h-2 w-full rounded-full bg-white/[0.05]">
                <div className="absolute left-1/2 top-0 h-full w-px bg-white/15" />
                <motion.div
                  className="absolute top-0 h-full rounded-full"
                  style={{
                    background: positive ? "#34d399" : "#fb7185",
                    left: positive ? "50%" : `${50 - w}%`,
                  }}
                  initial={{ width: 0 }}
                  whileInView={{ width: `${w}%` }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.7, delay: i * 0.05, ease: [0.16, 1, 0.3, 1] }}
                />
              </div>
              <p className="mt-1 text-[11px] leading-snug text-slate-500">{f.note}</p>
            </div>
          );
        })}
      </div>
    </GlassCard>
  );
}
