export function Footer() {
  const stack = [
    "Next.js 14", "TypeScript", "FastAPI", "NumPy", "Poisson · Dixon-Coles",
    "ELO", "Monte Carlo", "Framer Motion", "Recharts",
  ];
  return (
    <footer className="mt-24 border-t border-white/5">
      <div className="mx-auto w-full max-w-7xl px-5 py-12 sm:px-8">
        <div className="flex flex-col gap-8 md:flex-row md:items-start md:justify-between">
          <div className="max-w-md">
            <div className="flex items-center gap-2 text-lg font-bold text-white">
              Fut<span className="text-brand-gradient">balle</span>
            </div>
            <p className="mt-3 text-sm leading-relaxed text-slate-400">
              Аналитический инструмент предиктивной футбольной аналитики. Прогнозы —
              это вероятностные оценки с доверительными интервалами, а не гарантия
              исхода. Мы моделируем распределение результатов, а не обещаем счёт.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {stack.map((s) => (
              <span
                key={s}
                className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-slate-400"
              >
                {s}
              </span>
            ))}
          </div>
        </div>
        <div className="mt-10 flex flex-col gap-2 border-t border-white/5 pt-6 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <span>© {new Date().getFullYear()} Futballe · Demo dataset — не связано с реальными клубами.</span>
          <span>Отвечает за анализ, не за ставки. Играйте ответственно.</span>
        </div>
      </div>
    </footer>
  );
}
