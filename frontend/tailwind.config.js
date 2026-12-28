export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: { DEFAULT: "#0F172A", soft: "#64748B" },
        // Teal accent used for actions, links and highlights.
        brand: {
          50: "#EFFBF9",
          100: "#D5F4EF",
          200: "#A8E8DF",
          300: "#6DD5C8",
          400: "#2FBBAA",
          500: "#14A091",
          600: "#0D8478",
          700: "#0B6A61",
          800: "#0C554F",
          900: "#0D4642",
        },
        // Dark navy used for the sidebar and hero panels.
        navy: {
          400: "#8A9BB8",
          500: "#5E7090",
          600: "#3A4B68",
          700: "#26354F",
          800: "#18253B",
          900: "#0F1A2C",
          950: "#0A1220",
        },
        gold: "#F59E0B",
        canvas: "#F3F6FA",
        line: "#E2E8F0",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 16px rgba(15, 23, 42, 0.04)",
        lift: "0 8px 28px rgba(15, 23, 42, 0.10)",
      },
    },
  },
  plugins: [],
};
