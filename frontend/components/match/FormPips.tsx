import { resultColor } from "@/lib/format";

export function FormPips({ results, size = 22 }: { results: string; size?: number }) {
  const pips = results.split("").slice(-5);
  if (pips.length === 0) return <span className="text-xs text-slate-600">—</span>;
  return (
    <div className="flex gap-1">
      {pips.map((r, i) => (
        <span
          key={i}
          className="flex items-center justify-center rounded-md font-bold text-ink-950"
          style={{ background: resultColor(r), width: size, height: size, fontSize: size * 0.45 }}
        >
          {r === "W" ? "В" : r === "D" ? "Н" : "П"}
        </span>
      ))}
    </div>
  );
}
