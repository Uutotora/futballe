"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/format";

const LINKS = [
  { href: "/", label: "Главная" },
  { href: "/matches", label: "Матчи" },
  { href: "/table", label: "Таблицы" },
];

export function Nav() {
  const pathname = usePathname();
  return (
    <header className="sticky top-0 z-50">
      <div className="border-b border-white/5 bg-ink-950/70 backdrop-blur-xl">
        <div className="mx-auto flex h-16 w-full max-w-7xl items-center justify-between px-5 sm:px-8">
          <Link href="/" className="group flex items-center gap-2.5">
            <span className="relative flex h-9 w-9 items-center justify-center rounded-xl bg-brand-gradient shadow-glow">
              <span className="absolute inset-0 rounded-xl bg-brand-gradient opacity-60 blur-md transition group-hover:opacity-90" />
              <BallIcon className="relative h-5 w-5 text-ink-950" />
            </span>
            <span className="text-lg font-bold tracking-tight text-white">
              Fut<span className="text-brand-gradient">balle</span>
            </span>
            <span className="ml-1 hidden rounded-md border border-white/10 bg-white/5 px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-widest text-brand-300 sm:inline">
              AI
            </span>
          </Link>

          <nav className="flex items-center gap-1">
            {LINKS.map((l) => {
              const active = l.href === "/" ? pathname === "/" : pathname.startsWith(l.href);
              return (
                <Link
                  key={l.href}
                  href={l.href}
                  className={cn(
                    "relative rounded-lg px-3.5 py-2 text-sm font-medium transition",
                    active ? "text-white" : "text-slate-400 hover:text-white",
                  )}
                >
                  {active && (
                    <span className="absolute inset-0 rounded-lg border border-white/10 bg-white/5" />
                  )}
                  <span className="relative">{l.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>
      </div>
    </header>
  );
}

function BallIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className}>
      <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.6" />
      <path
        d="M12 7l3.2 2.3-1.2 3.7h-4l-1.2-3.7L12 7z"
        fill="currentColor"
      />
      <path
        d="M12 3.2v3.6M4.7 9.4l3 2.2M6.9 18.4l2.5-3M17.1 18.4l-2.5-3M19.3 9.4l-3 2.2"
        stroke="currentColor"
        strokeWidth="1.3"
        strokeLinecap="round"
      />
    </svg>
  );
}
