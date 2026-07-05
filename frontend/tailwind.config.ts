import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)"],
        mono: ["var(--font-mono)"],
      },
      colors: {
        // Deep near-black surfaces
        ink: {
          950: "#05070b",
          900: "#080b12",
          850: "#0b0f18",
          800: "#0f1420",
          750: "#141a28",
          700: "#1b2333",
          600: "#273041",
        },
        // Signature brand — teal / emerald
        brand: {
          DEFAULT: "#2dd4bf",
          50: "#effefb",
          200: "#99f6e4",
          300: "#5eead4",
          400: "#2dd4bf",
          500: "#14b8a6",
          600: "#0d9488",
        },
        // Secondary accent — violet
        accent: {
          DEFAULT: "#8b5cf6",
          400: "#a78bfa",
          500: "#8b5cf6",
          600: "#7c3aed",
        },
        // Outcome semantics
        win: "#34d399",
        draw: "#fbbf24",
        loss: "#fb7185",
        cyan: { 400: "#22d3ee" },
      },
      borderRadius: {
        "4xl": "2rem",
        "5xl": "2.5rem",
      },
      boxShadow: {
        glass: "0 1px 0 0 rgba(255,255,255,0.06) inset, 0 20px 50px -20px rgba(0,0,0,0.7)",
        glow: "0 0 0 1px rgba(45,212,191,0.15), 0 20px 60px -15px rgba(45,212,191,0.25)",
        "glow-violet": "0 0 0 1px rgba(139,92,246,0.18), 0 20px 60px -15px rgba(139,92,246,0.28)",
      },
      backgroundImage: {
        "brand-gradient": "linear-gradient(120deg,#2dd4bf 0%,#22d3ee 45%,#8b5cf6 100%)",
        "mesh": "radial-gradient(60% 60% at 15% 10%, rgba(45,212,191,0.14), transparent 60%), radial-gradient(50% 50% at 85% 5%, rgba(139,92,246,0.16), transparent 60%), radial-gradient(60% 60% at 70% 90%, rgba(34,211,238,0.08), transparent 60%)",
      },
      keyframes: {
        float: {
          "0%,100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-8px)" },
        },
        shimmer: {
          "100%": { transform: "translateX(100%)" },
        },
        "pulse-ring": {
          "0%": { transform: "scale(0.8)", opacity: "0.7" },
          "100%": { transform: "scale(2.4)", opacity: "0" },
        },
      },
      animation: {
        float: "float 6s ease-in-out infinite",
        shimmer: "shimmer 2s infinite",
        "pulse-ring": "pulse-ring 2.4s cubic-bezier(0.4,0,0.6,1) infinite",
      },
    },
  },
  plugins: [],
};

export default config;
