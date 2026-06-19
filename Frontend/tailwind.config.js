export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        odoo: {
          purple: "#714B67",
          light: "#F9F9F9",
          border: "#e0e0e0",
          text: "#212529",
          hover: "#F3F0F5",
        },
        segment: {
          champion: "#714B67",
          loyal: "#1F7AE0",
          "at-risk": "#F97316",
          dormant: "#6B7280",
          new: "#16A34A",
        },
        risk: {
          high: "#EF4444",
          medium: "#F97316",
          low: "#10B981",
        },
      },
      fontFamily: {
        dmsans: ["DM Sans", "sans-serif"],
      },
      boxShadow: {
        subtle: "0 1px 2px rgba(0,0,0,0.05)",
      },
    },
  },
  plugins: [],
};
