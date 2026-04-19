/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        mine: {
          bg: "rgb(var(--color-mine-bg) / <alpha-value>)",
          card: "rgb(var(--color-mine-card) / <alpha-value>)",
          surface: "rgb(var(--color-mine-surface) / <alpha-value>)",
          surfaceStrong: "rgb(var(--color-mine-surface-strong) / <alpha-value>)",
          surfaceElevated: "rgb(var(--color-mine-surface-elevated) / <alpha-value>)",
          console: "rgb(var(--color-mine-console) / <alpha-value>)",
          border: "rgb(var(--color-mine-border) / <alpha-value>)",
          text: "rgb(var(--color-mine-text) / <alpha-value>)",
          muted: "rgb(var(--color-mine-muted) / <alpha-value>)",
          warn: "rgb(var(--color-mine-warn) / <alpha-value>)",
          ok: "rgb(var(--color-mine-ok) / <alpha-value>)",
          danger: "rgb(var(--color-mine-danger) / <alpha-value>)",
          accent: "rgb(var(--color-mine-accent) / <alpha-value>)",
          onAccent: "rgb(var(--color-mine-on-accent) / <alpha-value>)",
        }
      },
      boxShadow: {
        soft: "0 10px 30px rgba(0,0,0,0.25)",
      },
      keyframes: {
        pulseGlow: {
          "0%, 100%": { boxShadow: "0 0 0px rgba(255,77,79,0.2)" },
          "50%": { boxShadow: "0 0 25px rgba(255,77,79,0.45)" },
        },
      },
      animation: {
        pulseGlow: "pulseGlow 1.5s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
