import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "var(--background)",
        foreground: "var(--foreground)",
        panel: "var(--panel)",
        border: "var(--border)",
        accent: "var(--accent)",
        accentWarm: "var(--accent-warm)",
        accentCool: "var(--accent-cool)",
        muted: "var(--muted)",
      },
      boxShadow: {
        glow: "0 18px 60px rgba(11, 51, 45, 0.12)",
      },
      borderRadius: {
        panel: "28px",
      },
    },
  },
  plugins: [],
};

export default config;
