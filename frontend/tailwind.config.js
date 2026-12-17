/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172033",
        muted: "#778198",
        brand: {
          50: "#eff6ff",
          100: "#dbeafe",
          500: "#5577f5",
          600: "#4364e8",
          700: "#3452cd",
        },
      },
      boxShadow: {
        panel: "0 16px 48px rgba(28, 43, 76, 0.08)",
      },
    },
  },
  plugins: [],
};
