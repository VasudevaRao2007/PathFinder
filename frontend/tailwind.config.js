/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          50: "#f0f4f8",
          100: "#d9e2ec",
          200: "#bcccdc",
          600: "#243b53",
          700: "#1b2e44",
          800: "#102a43",
          900: "#0b1e33",
        },
        tealbrand: {
          50: "#effcf6",
          100: "#c6f7e2",
          500: "#14919b",
          600: "#0e7c86",
          700: "#0a6c74",
        },
        warm: {
          50: "#fff7ed",
          100: "#ffedd5",
          500: "#f97316",
          600: "#ea580c",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "sans-serif"],
      },
    },
  },
  plugins: [],
};
