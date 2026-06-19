import React from "react";

const labels = {
  champion: "Champion",
  loyal: "Loyal",
  "at-risk": "À risque",
  dormant: "Dormant",
  new: "Nouveau",
};

const colors = {
  champion: "#714B67",
  loyal: "#1F7AE0",
  "at-risk": "#F97316",
  dormant: "#6B7280",
  new: "#16A34A",
};

export default function RFMBadge({ segment, colorKey }) {
  const label = segment || labels[colorKey] || "Nouveau";
  const color = colors[colorKey] || colors.new;
  return (
    <span
      className="odoo-badge"
      style={{ backgroundColor: `${color}20`, color }}
    >
      {label}
    </span>
  );
}
