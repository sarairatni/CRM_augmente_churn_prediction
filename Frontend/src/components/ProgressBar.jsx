import React from "react";
import { formatPercent } from "../utils/format";

const getColor = (value) => {
  if (value >= 70) return "#EF4444";
  if (value >= 40) return "#F97316";
  return "#10B981";
};

export default function ProgressBar({
  value = 0,
  showLabel = true,
  height = "h-2",
}) {
  const numeric = Number.isFinite(value) ? value : 0;
  const safeValue = Math.min(100, Math.max(0, numeric));
  const color = getColor(safeValue);

  return (
    <div className="w-full">
      {showLabel && (
        <div className="text-xs text-gray-600 mb-1">
          {formatPercent(safeValue)}
        </div>
      )}
      <div className={`progress-bar ${height}`}>
        <div
          className="progress-fill"
          style={{ width: `${safeValue}%`, backgroundColor: color }}
        />
      </div>
    </div>
  );
}
