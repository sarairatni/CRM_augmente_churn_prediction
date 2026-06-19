import React from "react";

const config = {
  High: { label: "Élevé", classes: "bg-red-100 text-red-800" },
  Medium: { label: "Moyen", classes: "bg-orange-100 text-orange-800" },
  Low: { label: "Faible", classes: "bg-green-100 text-green-800" },
};

export default function RiskBadge({ level }) {
  const badge = config[level] || config.Low;
  return <span className={`odoo-badge ${badge.classes}`}>{badge.label}</span>;
}
