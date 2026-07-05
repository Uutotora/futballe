"use client";

import { GlassCard } from "@/components/ui";
import { pct } from "@/lib/format";
import type { Prediction } from "@/lib/types";

export function ModelComparison({ prediction }: { prediction: Prediction }) {
  const models = prediction.models;
  const bestLoss = Math.min(...models.map((m) => m.log_loss_cv));

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Сравнение моделей</h3>
      <p className="mb-5 text-xs text-slate-500">
        Веса ансамбля назначаются по log-loss на истории — чем ниже, тем больше вклад.
      </p>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[520px] text-sm">
          <thead>
            <tr className="text-left text-[11px] uppercase tracking-wide text-slate-500">
              <th className="pb-2 font-medium">Модель</th>
              <th className="pb-2 text-center font-medium">П1</th>
              <th className="pb-2 text-center font-medium">Х</th>
              <th className="pb-2 text-center font-medium">П2</th>
              <th className="pb-2 text-center font-medium">log-loss</th>
              <th className="pb-2 text-right font-medium">Вес</th>
            </tr>
          </thead>
          <tbody>
            {models.map((m) => {
              const isBest = m.log_loss_cv === bestLoss;
              const isEnsemble = m.name === "Stacking Ensemble";
              return (
                <tr
                  key={m.name}
                  className={`border-t border-white/5 ${isEnsemble ? "bg-brand-400/[0.06]" : ""}`}
                >
                  <td className="py-2.5">
                    <div className="flex items-center gap-2">
                      <span className={`font-medium ${isEnsemble ? "text-brand-200" : "text-white"}`}>
                        {m.name}
                      </span>
                      {isBest && (
                        <span className="rounded bg-brand-400/15 px-1.5 py-0.5 text-[9px] font-bold uppercase text-brand-300">
                          лучшая
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="py-2.5 text-center tabular text-slate-300">{pct(m.home)}</td>
                  <td className="py-2.5 text-center tabular text-slate-300">{pct(m.draw)}</td>
                  <td className="py-2.5 text-center tabular text-slate-300">{pct(m.away)}</td>
                  <td className="py-2.5 text-center tabular text-slate-400">{m.log_loss_cv.toFixed(3)}</td>
                  <td className="py-2.5">
                    <div className="flex items-center justify-end gap-2">
                      <div className="h-1.5 w-16 overflow-hidden rounded-full bg-white/[0.06]">
                        <div
                          className="h-full rounded-full bg-brand-gradient"
                          style={{ width: `${Math.min(m.weight, 1) * 100}%` }}
                        />
                      </div>
                      <span className="w-9 text-right text-xs font-semibold text-white tabular">
                        {isEnsemble ? "—" : pct(m.weight)}
                      </span>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </GlassCard>
  );
}
