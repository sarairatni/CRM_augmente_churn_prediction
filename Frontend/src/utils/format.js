export const toNumber = (value) => {
  if (value === null || value === undefined || value === "") return null;
  const parsed =
    typeof value === "number" ? value : Number(String(value).replace(",", "."));
  return Number.isFinite(parsed) ? parsed : null;
};

export const toBoolean = (value) => {
  if (typeof value === "boolean") return value;
  if (typeof value === "number") return value > 0;
  if (typeof value === "string") {
    const normalized = value.trim().toLowerCase();
    return ["yes", "oui", "true", "1", "churn", "y"].includes(normalized);
  }
  return false;
};

export const formatValue = (value, options = {}) => {
  const { suffix = "", precision = 2 } = options;
  if (value === null || value === undefined || value === "") return "-";
  if (typeof value === "number") return `${value.toFixed(precision)}${suffix}`;
  return `${value}${suffix}`;
};

export const formatPercent = (value) => {
  if (value === null || value === undefined || Number.isNaN(value)) return "-";
  return `${Number(value).toFixed(1)}%`;
};

export const isChurnPrediction = (value) => {
  if (typeof value === "boolean") return value;
  if (typeof value === "number") return value > 0;
  if (!value) return false;
  const normalized = String(value)
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");
  return (
    normalized.includes("yes") ||
    normalized.includes("churn") ||
    normalized.includes("oui") ||
    normalized.includes("risque") ||
    normalized.includes("a risque") ||
    normalized.includes("surveiller")
  );
};
