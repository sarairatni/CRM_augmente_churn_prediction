import React, { useContext, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { DataContext } from "../context/DataContext";
import { formatPercent, isChurnPrediction } from "../utils/format";
import Loading from "../components/Loading";

const COLORS = {
  primary: "#714B67",
  riskHigh: "#EF4444",
  riskMedium: "#F97316",
  riskLow: "#10B981",
  champion: "#714B67",
  loyal: "#1F7AE0",
  "at-risk": "#F97316",
  dormant: "#6B7280",
  new: "#16A34A",
};

const SEGMENT_COLORS = {
  Champion: COLORS.champion,
  Loyal: COLORS.loyal,
  "À risque": COLORS["at-risk"],
  Dormant: COLORS.dormant,
  Nouveau: COLORS.new,
};

const KPICard = ({ label, value }) => (
  <div className="odoo-card p-6">
    <p className="text-sm font-semibold text-gray-600 mb-2">{label}</p>
    <p className="text-3xl font-bold text-odoo-purple">{value}</p>
  </div>
);

const ChartCard = ({ title, children }) => (
  <div className="odoo-card p-6">
    <h3 className="text-lg font-semibold text-gray-900 mb-4">{title}</h3>
    {children}
  </div>
);

export default function Dashboard() {
  const { customers, loading, error } = useContext(DataContext);
  const [page, setPage] = useState(1);

  const stats = useMemo(() => {
    const total = customers.length;
    const churnPredicted = customers.filter((c) =>
      isChurnPrediction(c.prediction_churn),
    ).length;
    const avgChurnScore =
      customers.reduce((sum, c) => sum + (c.churn_score_percent ?? 0), 0) /
      (total || 1);
    const highRisk = customers.filter((c) => c.risk_level === "High").length;
    const loyalty = customers.filter((c) => c.loyalty_member).length;

    const riskDistribution = [
      {
        name: "Élevé",
        value: customers.filter((c) => c.risk_level === "High").length,
      },
      {
        name: "Moyen",
        value: customers.filter((c) => c.risk_level === "Medium").length,
      },
      {
        name: "Faible",
        value: customers.filter((c) => c.risk_level === "Low").length,
      },
    ];

    const churned = customers.filter((c) => c.churned).length;
    const churnPie = [
      { name: "Churn", value: churned },
      { name: "Non churn", value: total - churned },
    ];

    const causes = customers.reduce((acc, customer) => {
      if (!customer.cause_principale) return acc;
      acc[customer.cause_principale] =
        (acc[customer.cause_principale] || 0) + 1;
      return acc;
    }, {});
    const topCauses = Object.entries(causes)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10)
      .map(([name, value]) => ({ name, value }));

    const priorityDist = customers.reduce((acc, customer) => {
      const key = customer.priorite_action || "Faible";
      acc[key] = (acc[key] || 0) + 1;
      return acc;
    }, {});

    const rfmDist = customers.reduce((acc, customer) => {
      acc[customer.rfm_segment] = (acc[customer.rfm_segment] || 0) + 1;
      return acc;
    }, {});

    const bucketValues = {
      "0-12": [],
      "12-24": [],
      "24-36": [],
      "36+": [],
    };
    customers.forEach((customer) => {
      const age = customer.account_age_months ?? 0;
      const bucket =
        age <= 12 ? "0-12" : age <= 24 ? "12-24" : age <= 36 ? "24-36" : "36+";
      bucketValues[bucket].push(customer.churn_score_percent ?? 0);
    });

    const churnByAge = Object.entries(bucketValues).map(([bucket, values]) => {
      const avg = values.length
        ? values.reduce((a, b) => a + b, 0) / values.length
        : 0;
      return { bucket, value: Number(avg.toFixed(1)) };
    });

    const scatterFilter = (item) =>
      Number.isFinite(item.engagement_score) &&
      Number.isFinite(item.churn_score_percent);

    const scatterData = {
      High: customers
        .filter((c) => c.risk_level === "High")
        .filter(scatterFilter),
      Medium: customers
        .filter((c) => c.risk_level === "Medium")
        .filter(scatterFilter),
      Low: customers
        .filter((c) => c.risk_level === "Low")
        .filter(scatterFilter),
    };

    return {
      total,
      churnPredicted,
      avgChurnScore,
      highRisk,
      loyalty,
      riskDistribution,
      churnPie,
      topCauses,
      priorityDist,
      rfmDist,
      churnByAge,
      scatterData,
    };
  }, [customers]);

  if (loading) return <Loading />;
  if (error) return <div className="p-6 text-red-600">{error}</div>;

  return (
    <div className="p-6 space-y-6">
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <KPICard label="Total clients" value={stats.total} />
        <KPICard
          label="Churn prédit"
          value={formatPercent(
            (stats.churnPredicted / (stats.total || 1)) * 100,
          )}
        />
        <KPICard
          label="Score churn moyen"
          value={formatPercent(stats.avgChurnScore)}
        />
        <KPICard
          label="Risque élevé"
          value={formatPercent((stats.highRisk / (stats.total || 1)) * 100)}
        />
        <KPICard
          label="Membres fidélité"
          value={formatPercent((stats.loyalty / (stats.total || 1)) * 100)}
        />
      </div>

      <div className="flex items-center justify-between">
        <div className="text-sm text-gray-500">Page {page} / 2</div>
        <div className="flex gap-2">
          <button
            onClick={() => setPage(1)}
            className={`px-3 py-2 rounded-lg text-sm ${
              page === 1
                ? "bg-odoo-purple text-white"
                : "border border-odoo-border hover:bg-odoo-light"
            }`}
          >
            1
          </button>
          <button
            onClick={() => setPage(2)}
            className={`px-3 py-2 rounded-lg text-sm ${
              page === 2
                ? "bg-odoo-purple text-white"
                : "border border-odoo-border hover:bg-odoo-light"
            }`}
          >
            2
          </button>
        </div>
      </div>

      {page === 1 && (
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
          <ChartCard title="Distribution des niveaux de risque">
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={stats.riskDistribution}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                  <Cell fill={COLORS.riskHigh} />
                  <Cell fill={COLORS.riskMedium} />
                  <Cell fill={COLORS.riskLow} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Churn historique">
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={stats.churnPie}
                  dataKey="value"
                  nameKey="name"
                  outerRadius={90}
                  label={({ name, percent }) =>
                    `${name} ${(percent * 100).toFixed(0)}%`
                  }
                >
                  <Cell fill={COLORS.riskHigh} />
                  <Cell fill={COLORS.riskLow} />
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>
      )}

      {page === 2 && (
        <>
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
            <ChartCard title="Distribution des priorités d'action">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart
                  data={Object.entries(stats.priorityDist).map(
                    ([name, value]) => ({
                      name,
                      value,
                    }),
                  )}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar
                    dataKey="value"
                    fill={COLORS.primary}
                    radius={[8, 8, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>

            <ChartCard title="Segments RFM">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart
                  data={Object.entries(stats.rfmDist).map(([name, value]) => ({
                    name,
                    value,
                  }))}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                    {Object.keys(stats.rfmDist).map((segment, index) => (
                      <Cell
                        key={`${segment}-${index}`}
                        fill={SEGMENT_COLORS[segment] || COLORS.primary}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>
          </div>

          <ChartCard title="Top 10 causes principales">
            <ResponsiveContainer width="100%" height={320}>
              <BarChart
                data={stats.topCauses}
                layout="vertical"
                margin={{ left: 200 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" />
                <YAxis dataKey="name" type="category" width={200} />
                <Tooltip />
                <Bar
                  dataKey="value"
                  fill={COLORS.primary}
                  radius={[0, 8, 8, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
            <ChartCard title="Score churn moyen par ancienneté (mois)">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={stats.churnByAge}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="bucket" />
                  <YAxis />
                  <Tooltip />
                  <Bar
                    dataKey="value"
                    fill={COLORS.primary}
                    radius={[8, 8, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </ChartCard>

            <ChartCard title="Engagement vs score churn">
              <ResponsiveContainer width="100%" height={280}>
                <ScatterChart>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="engagement_score"
                    name="Engagement"
                    type="number"
                  />
                  <YAxis
                    dataKey="churn_score_percent"
                    name="Churn"
                    type="number"
                  />
                  <Tooltip cursor={{ strokeDasharray: "3 3" }} />
                  <Legend />
                  <Scatter
                    name="Risque élevé"
                    data={stats.scatterData.High}
                    fill={COLORS.riskHigh}
                  />
                  <Scatter
                    name="Risque moyen"
                    data={stats.scatterData.Medium}
                    fill={COLORS.riskMedium}
                  />
                  <Scatter
                    name="Risque faible"
                    data={stats.scatterData.Low}
                    fill={COLORS.riskLow}
                  />
                </ScatterChart>
              </ResponsiveContainer>
            </ChartCard>
          </div>
        </>
      )}
    </div>
  );
}
