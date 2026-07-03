import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        sahara: {
          50: "#fffbff",
          100: "#f5f0eb",
          200: "#d8c2b9",
          300: "#e8935a",
          400: "#c2652a",
          500: "#8b4513",
          600: "#85736b",
          700: "#201a18",
          800: "#ba1a1a",
          900: "#2e7d32",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [],
} satisfies Config;
