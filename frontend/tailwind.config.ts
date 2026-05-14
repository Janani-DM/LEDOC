import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  safelist: ["bg-paper", "bg-paper-surface", "text-paper"],
  theme: {
    extend: {
      colors: {
        brand: { DEFAULT: "#00072d", muted: "#0a1f42", faint: "#1a3555" },
        ink: { DEFAULT: "#00072d", secondary: "#0a1f42", muted: "#1a3555" },
        paper: { DEFAULT: "#ffffff", surface: "#f7f8f9" },
      },
      fontFamily: {
        display: ["var(--font-playfair)", "serif"],
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
      },
      animation: {
        "fade-up": "fade-up 0.75s cubic-bezier(0.22, 1, 0.36, 1) forwards",
        "float-vector": "float-vector 7s ease-in-out infinite",
      },
      keyframes: {
        "fade-up": {
          from: { opacity: "0", transform: "translateY(18px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
        "float-vector": {
          "0%, 100%": { transform: "translateY(0) rotate(0deg)" },
          "33%": { transform: "translateY(-10px) rotate(-1deg)" },
          "66%": { transform: "translateY(4px) rotate(1deg)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
