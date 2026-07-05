import { clsx, type ClassValue } from "clsx";

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs);
}

export const pct = (p: number, digits = 0) => `${(p * 100).toFixed(digits)}%`;

export const dec = (n: number, digits = 2) => n.toFixed(digits);

export function kickoffLabel(iso: string): { day: string; time: string; rel: string } {
  const d = new Date(iso);
  const day = d.toLocaleDateString("ru-RU", { day: "2-digit", month: "short" });
  const time = d.toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" });
  const now = Date.now();
  const diffH = (d.getTime() - now) / 3.6e6;
  let rel = "";
  if (diffH > 0 && diffH < 48) rel = diffH < 24 ? "сегодня" : "завтра";
  else if (diffH >= 48) rel = `через ${Math.round(diffH / 24)} дн.`;
  return { day, time, rel };
}

export const IMPORTANCE_LABEL: Record<string, string> = {
  low: "Товарищеский",
  normal: "Тур",
  high: "Топ-матч",
  derby: "Дерби",
  title_decider: "За титул",
  relegation_sixpointer: "За выживание",
};

export const WEATHER_LABEL: Record<string, string> = {
  clear: "Ясно",
  cloudy: "Облачно",
  rain: "Дождь",
  heavy_rain: "Ливень",
  snow: "Снег",
  wind: "Ветер",
};

export const WEATHER_ICON: Record<string, string> = {
  clear: "☀️", cloudy: "☁️", rain: "🌧️", heavy_rain: "⛈️", snow: "🌨️", wind: "💨",
};

export const POSITION_LABEL: Record<string, string> = {
  GK: "Вратарь", DEF: "Защитник", MID: "Полузащитник", FWD: "Нападающий",
};

// Semantic outcome colours (consistent everywhere: home=win green, draw=amber, away=rose)
export const OUTCOME_COLOR = {
  home: "#34d399",
  draw: "#fbbf24",
  away: "#fb7185",
} as const;

export function resultColor(r: string) {
  if (r === "W") return "#34d399";
  if (r === "D") return "#fbbf24";
  return "#fb7185";
}

export function initials(name: string) {
  return name
    .split(" ")
    .map((w) => w[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
}
