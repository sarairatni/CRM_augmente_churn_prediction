import React, { createContext, useEffect, useMemo, useState } from "react";
import * as XLSX from "xlsx";
import { toBoolean, toNumber } from "../utils/format";

export const DataContext = createContext();

const computeQuartiles = (values) => {
  if (!values.length) return [0, 0, 0];
  const sorted = [...values].sort((a, b) => a - b);
  const q1 = sorted[Math.floor(sorted.length * 0.25)];
  const q2 = sorted[Math.floor(sorted.length * 0.5)];
  const q3 = sorted[Math.floor(sorted.length * 0.75)];
  return [q1, q2, q3];
};

const computeRFMScores = (customers) => {
  const recencyValues = customers
    .map((c) => c.days_since_last_purchase)
    .filter((v) => v !== null);
  const frequencyValues = customers
    .map((c) => c.total_orders)
    .filter((v) => v !== null);
  const monetaryValues = customers
    .map((c) => c.avg_order_value)
    .filter((v) => v !== null);

  const [r1, r2, r3] = computeQuartiles(recencyValues);
  const [f1, f2, f3] = computeQuartiles(frequencyValues);
  const [m1, m2, m3] = computeQuartiles(monetaryValues);

  const scoreRecency = (value) => {
    if (value === null) return 1;
    if (value <= r1) return 4;
    if (value <= r2) return 3;
    if (value <= r3) return 2;
    return 1;
  };

  const scoreFrequency = (value) => {
    if (value === null) return 1;
    if (value >= f3) return 4;
    if (value >= f2) return 3;
    if (value >= f1) return 2;
    return 1;
  };

  const scoreMonetary = (value) => {
    if (value === null) return 1;
    if (value >= m3) return 4;
    if (value >= m2) return 3;
    if (value >= m1) return 2;
    return 1;
  };

  return customers.map((customer) => {
    const R = scoreRecency(customer.days_since_last_purchase);
    const F = scoreFrequency(customer.total_orders);
    const M = scoreMonetary(customer.avg_order_value);

    let segment = "Nouveau";
    let segmentColor = "new";

    if (R >= 3 && F >= 3 && M >= 3) {
      segment = "Champion";
      segmentColor = "champion";
    } else if (R >= 3 && F >= 2) {
      segment = "Loyal";
      segmentColor = "loyal";
    } else if (R <= 2 && F >= 3) {
      segment = "À risque";
      segmentColor = "at-risk";
    } else if (R <= 2 && F <= 2 && M >= 2) {
      segment = "Dormant";
      segmentColor = "dormant";
    }

    return {
      ...customer,
      rfm_score: { R, F, M },
      rfm_segment: segment,
      rfm_segment_color: segmentColor,
    };
  });
};

const normalizeText = (value) =>
  String(value ?? "")
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");

const normalizeRiskLevel = (value) => {
  const normalized = normalizeText(value);
  if (normalized.includes("elev") || normalized.includes("haut") || normalized.includes("high")) {
    return "High";
  }
  if (normalized.includes("moy") || normalized.includes("medium")) {
    return "Medium";
  }
  if (normalized.includes("faible") || normalized.includes("low")) {
    return "Low";
  }
  return "Low";
};

const normalizePriority = (value) => {
  const normalized = normalizeText(value);
  if (normalized.includes("tres") || normalized.includes("haute")) return "Haute";
  if (normalized.includes("moy")) return "Moyenne";
  if (normalized.includes("faible")) return "Faible";
  return "Faible";
};

const normalizeCustomer = (row) => ({
  Customer_ID: row.Customer_ID ?? row.customer_id ?? row.id,
  account_age_months: toNumber(row.account_age_months),
  avg_order_value: toNumber(row.avg_order_value),
  total_orders: toNumber(row.total_orders),
  days_since_last_purchase: toNumber(row.days_since_last_purchase),
  discount_usage_rate: toNumber(row.discount_usage_rate),
  return_rate: toNumber(row.return_rate),
  customer_support_tickets: toNumber(row.customer_support_tickets),
  loyalty_member: toBoolean(row.loyalty_member),
  browsing_frequency_per_week: toNumber(row.browsing_frequency_per_week),
  cart_abandonment_rate: toNumber(row.cart_abandonment_rate),
  product_review_score_avg: toNumber(row.product_review_score_avg),
  engagement_score: toNumber(row.engagement_score),
  satisfaction_score: toNumber(row.satisfaction_score),
  price_sensitivity_index: toNumber(row.price_sensitivity_index),
  churned: toBoolean(row.churned),
  client_name: row.client_name ?? "-",
  commentaire_client: row.commentaire_client ?? null,
  commentaire_type: row.commentaire_type ?? null,
  churn_score: toNumber(row.churn_score),
  churn_score_percent: toNumber(row.churn_score_percent),
  risk_level: normalizeRiskLevel(row.risk_level),
  prediction_churn: row.prediction_churn ?? "Stable",
  cause_principale: row.cause_principale ?? null,
  action_recommandee: row.action_recommandee ?? null,
  priorite_action: normalizePriority(row.priorite_action),
  resume_ia: row.resume_ia ?? null,
});

export function DataProvider({ children }) {
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const sources = [
          "/Data/final/smartretention_sample_250.csv",
          "/Data/final/sample_250_summary.xlsx",
        ];

        let rawData = null;

        for (const source of sources) {
          const response = await fetch(source);
          if (!response.ok) continue;
          if (source.endsWith(".csv")) {
            const text = await response.text();
            const workbook = XLSX.read(text, { type: "string" });
            const sheet = workbook.Sheets[workbook.SheetNames[0]];
            rawData = XLSX.utils.sheet_to_json(sheet);
          } else {
            const arrayBuffer = await response.arrayBuffer();
            const workbook = XLSX.read(arrayBuffer, { type: "array" });
            const sheet = workbook.Sheets[workbook.SheetNames[0]];
            rawData = XLSX.utils.sheet_to_json(sheet);
          }
          if (rawData?.length) break;
        }

        if (!rawData?.length) {
          throw new Error("Aucune donnée disponible.");
        }

        const normalized = rawData.map(normalizeCustomer);
        const customersWithRFM = computeRFMScores(normalized);
        setCustomers(customersWithRFM);
        setError(null);
      } catch (err) {
        setError("Erreur lors du chargement des données.");
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  const value = useMemo(
    () => ({ customers, loading, error }),
    [customers, loading, error],
  );

  return <DataContext.Provider value={value}>{children}</DataContext.Provider>;
}
