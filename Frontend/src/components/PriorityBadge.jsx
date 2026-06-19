import React from "react";

const config = {
  Haute: "bg-red-100 text-red-800",
  Moyenne: "bg-orange-100 text-orange-800",
  Faible: "bg-green-100 text-green-800",
};

export default function PriorityBadge({ priority }) {
  const classes = config[priority] || "bg-gray-100 text-gray-800";
  return (
    <span className={`odoo-badge ${classes}`}>{priority || "Faible"}</span>
  );
}
