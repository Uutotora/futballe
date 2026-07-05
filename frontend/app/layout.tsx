import type { Metadata, Viewport } from "next";

import { Footer } from "@/components/Footer";
import { Nav } from "@/components/Nav";

import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "Futballe — AI-аналитика футбольных матчей",
  description:
    "Предиктивная футбольная аналитика на базе ML: Poisson/Dixon-Coles, ELO, стекинг-ансамбль и симуляция 100 000 матчей Монте-Карло. Вероятности исходов с доверительными интервалами.",
  keywords: ["football", "analytics", "xG", "prediction", "Monte Carlo", "Poisson", "ELO"],
};

export const viewport: Viewport = {
  themeColor: "#05070b",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <body>
        <Providers>
          <Nav />
          <main>{children}</main>
          <Footer />
        </Providers>
      </body>
    </html>
  );
}
