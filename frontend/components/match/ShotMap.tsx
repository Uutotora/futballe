"use client";

import { motion } from "framer-motion";

import { GlassCard } from "@/components/ui";
import type { MatchPage } from "@/lib/types";

// Expected shot map on a half-pitch per team. x = progress to goal (0..100),
// y = width (0..100). Marker size scales with xG.
export function ShotMap({ data }: { data: MatchPage }) {
  const shots = data.shot_map;
  const home = shots.filter((s) => s.team === "home");
  const away = shots.filter((s) => s.team === "away");

  return (
    <GlassCard className="p-6">
      <h3 className="mb-1 text-lg font-bold text-white">Ожидаемая карта ударов</h3>
      <p className="mb-5 text-xs text-slate-500">Размер точки — качество момента (xG)</p>
      <div className="grid gap-4 sm:grid-cols-2">
        <HalfPitch title={data.home.short_name} color={data.home.primary_color} shots={home} />
        <HalfPitch title={data.away.short_name} color={data.away.primary_color} shots={away} />
      </div>
    </GlassCard>
  );
}

function HalfPitch({
  title,
  color,
  shots,
}: {
  title: string;
  color: string;
  shots: { x: number; y: number; xg: number }[];
}) {
  const totalXg = shots.reduce((a, s) => a + s.xg, 0);
  return (
    <div>
      <div className="mb-2 flex items-center justify-between text-xs">
        <span className="font-semibold" style={{ color }}>{title}</span>
        <span className="text-slate-500 tabular">{shots.length} ударов · xG {totalXg.toFixed(2)}</span>
      </div>
      <div className="relative aspect-[3/2] w-full overflow-hidden rounded-xl border border-white/8 bg-[#0a1512]">
        <svg viewBox="0 0 150 100" className="absolute inset-0 h-full w-full">
          {/* pitch markings (attacking third, goal on the right) */}
          <rect x="0" y="0" width="150" height="100" fill="url(#grass)" />
          <defs>
            <linearGradient id="grass" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#0a1512" />
              <stop offset="100%" stopColor="#0e1c17" />
            </linearGradient>
          </defs>
          <g stroke="rgba(255,255,255,0.14)" fill="none" strokeWidth="0.6">
            <rect x="1" y="1" width="148" height="98" />
            <rect x="108" y="21" width="41" height="58" />
            <rect x="132" y="38" width="17" height="24" />
            <line x1="1" y1="1" x2="1" y2="99" />
            <circle cx="102" cy="50" r="9" />
          </g>
          <rect x="149" y="44" width="1.5" height="12" fill={color} opacity="0.8" />
          {shots.map((s, i) => {
            const cx = (s.x / 100) * 148 + 1;
            const cy = (s.y / 100) * 98 + 1;
            const r = 1.5 + s.xg * 6;
            return (
              <motion.circle
                key={i}
                cx={cx}
                cy={cy}
                initial={{ r: 0, opacity: 0 }}
                whileInView={{ r, opacity: 0.85 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: i * 0.03 }}
                fill={color}
                stroke="rgba(255,255,255,0.5)"
                strokeWidth="0.3"
              />
            );
          })}
        </svg>
      </div>
    </div>
  );
}
