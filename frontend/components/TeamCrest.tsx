import { cn } from "@/lib/format";
import type { TeamSummary } from "@/lib/types";

// Generated crest — a gradient monogram badge. Stands in for a club logo while
// staying perfectly consistent with each team's colour identity.
export function TeamCrest({
  team,
  size = 44,
  className,
}: {
  team: Pick<TeamSummary, "short_name" | "primary_color" | "secondary_color" | "name">;
  size?: number;
  className?: string;
}) {
  const id = `crest-${team.short_name}-${team.primary_color.replace("#", "")}`;
  return (
    <div
      className={cn("relative shrink-0", className)}
      style={{ width: size, height: size }}
      title={team.name}
    >
      <svg viewBox="0 0 48 48" width={size} height={size} aria-hidden>
        <defs>
          <linearGradient id={id} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor={team.primary_color} />
            <stop offset="100%" stopColor={team.secondary_color} />
          </linearGradient>
        </defs>
        <path
          d="M24 2l16 5v13c0 11-7 19-16 25C15 39 8 31 8 20V7l16-5z"
          fill={`url(#${id})`}
          stroke="rgba(255,255,255,0.22)"
          strokeWidth="1"
        />
        <path
          d="M24 2l16 5v13c0 11-7 19-16 25C15 39 8 31 8 20V7l16-5z"
          fill="none"
          stroke="rgba(255,255,255,0.10)"
          strokeWidth="0.5"
          transform="scale(0.86) translate(3.9,3.5)"
        />
      </svg>
      <span
        className="absolute inset-0 flex items-center justify-center font-bold text-white"
        style={{ fontSize: size * 0.3, textShadow: "0 1px 3px rgba(0,0,0,0.6)" }}
      >
        {team.short_name}
      </span>
    </div>
  );
}
