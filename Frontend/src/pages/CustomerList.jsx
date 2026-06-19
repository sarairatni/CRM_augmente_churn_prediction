import React, { useContext, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { DataContext } from "../context/DataContext";
import { isChurnPrediction } from "../utils/format";
import Loading from "../components/Loading";
import RiskBadge from "../components/RiskBadge";
import PriorityBadge from "../components/PriorityBadge";
import RFMBadge from "../components/RFMBadge";
import ProgressBar from "../components/ProgressBar";

const ITEMS_PER_PAGE = 10;

const SearchIcon = ({ className }) => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    className={className}
    aria-hidden="true"
  >
    <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-4.3-4.3" />
    <circle
      cx="11"
      cy="11"
      r="6"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </svg>
);

const ShieldIcon = ({ className }) => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    className={className}
    aria-hidden="true"
  >
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      d="M12 3l7 3v6c0 5-3.5 8-7 9-3.5-1-7-4-7-9V6l7-3z"
    />
  </svg>
);

const AlertIcon = ({ className }) => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    className={className}
    aria-hidden="true"
  >
    <path strokeLinecap="round" strokeLinejoin="round" d="M12 3l9 16H3L12 3z" />
    <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v4m0 4h.01" />
  </svg>
);

const LayersIcon = ({ className }) => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    className={className}
    aria-hidden="true"
  >
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      d="M12 4l8 4-8 4-8-4 8-4z"
    />
    <path strokeLinecap="round" strokeLinejoin="round" d="M20 12l-8 4-8-4" />
  </svg>
);

export default function CustomerList() {
  const navigate = useNavigate();
  const { customers, loading, error } = useContext(DataContext);
  const [search, setSearch] = useState("");
  const [riskFilter, setRiskFilter] = useState("All");
  const [churnFilter, setChurnFilter] = useState("All");
  const [rfmFilter, setRfmFilter] = useState("All");
  const [page, setPage] = useState(1);

  const rfmSegments = useMemo(
    () =>
      Array.from(new Set(customers.map((c) => c.rfm_segment))).filter(Boolean),
    [customers],
  );

  const filtered = useMemo(() => {
    return customers.filter((customer) => {
      const matchesSearch =
        !search ||
        customer.client_name?.toLowerCase().includes(search.toLowerCase());
      const matchesRisk =
        riskFilter === "All" || customer.risk_level === riskFilter;
      const matchesChurn =
        churnFilter === "All" ||
        (churnFilter === "Churn"
          ? isChurnPrediction(customer.prediction_churn)
          : !isChurnPrediction(customer.prediction_churn));
      const matchesRfm =
        rfmFilter === "All" || customer.rfm_segment === rfmFilter;
      return matchesSearch && matchesRisk && matchesChurn && matchesRfm;
    });
  }, [customers, search, riskFilter, churnFilter, rfmFilter]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / ITEMS_PER_PAGE));
  const startIndex = (page - 1) * ITEMS_PER_PAGE;
  const paginated = filtered.slice(startIndex, startIndex + ITEMS_PER_PAGE);

  if (loading) return <Loading />;
  if (error) return <div className="p-6 text-red-600">{error}</div>;

  return (
    <div className="p-6 space-y-6">
      <div className="odoo-card p-6">
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
          <div className="relative">
            <SearchIcon className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
            <input
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
                setPage(1);
              }}
              placeholder="Rechercher par nom de client"
              className="w-full pl-10 pr-3 py-2 border border-odoo-border rounded-lg focus:outline-none focus:ring-2 focus:ring-odoo-purple"
            />
          </div>
          <div className="relative">
            <ShieldIcon className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
            <select
              value={riskFilter}
              onChange={(event) => {
                setRiskFilter(event.target.value);
                setPage(1);
              }}
              className="w-full pl-10 pr-3 py-2 border border-odoo-border rounded-lg appearance-none"
            >
              <option value="All">Tous les risques</option>
              <option value="High">Élevé</option>
              <option value="Medium">Moyen</option>
              <option value="Low">Faible</option>
            </select>
          </div>
          <div className="relative">
            <AlertIcon className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
            <select
              value={churnFilter}
              onChange={(event) => {
                setChurnFilter(event.target.value);
                setPage(1);
              }}
              className="w-full pl-10 pr-3 py-2 border border-odoo-border rounded-lg appearance-none"
            >
              <option value="All">Toutes les prédictions</option>
              <option value="Churn">Churn</option>
              <option value="NoChurn">Pas de churn</option>
            </select>
          </div>
          <div className="relative">
            <LayersIcon className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
            <select
              value={rfmFilter}
              onChange={(event) => {
                setRfmFilter(event.target.value);
                setPage(1);
              }}
              className="w-full pl-10 pr-3 py-2 border border-odoo-border rounded-lg appearance-none"
            >
              <option value="All">Tous les segments RFM</option>
              {rfmSegments.map((segment) => (
                <option key={segment} value={segment}>
                  {segment}
                </option>
              ))}
            </select>
          </div>
          <div className="text-sm text-gray-600 flex items-center justify-end">
            {filtered.length} client(s)
          </div>
        </div>
      </div>

      <div className="odoo-card overflow-hidden">
        <table className="w-full border-collapse">
          <thead className="bg-white">
            <tr className="border-b border-odoo-border">
              <th className="text-left px-4 py-3 text-sm font-semibold text-gray-700">
                Nom
              </th>
              <th className="text-left px-4 py-3 text-sm font-semibold text-gray-700">
                Score churn %
              </th>
              <th className="text-left px-4 py-3 text-sm font-semibold text-gray-700">
                Risque
              </th>
              <th className="text-left px-4 py-3 text-sm font-semibold text-gray-700">
                Cause principale
              </th>
              <th className="text-left px-4 py-3 text-sm font-semibold text-gray-700">
                Action recommandée
              </th>
              <th className="text-left px-4 py-3 text-sm font-semibold text-gray-700">
                Priorité
              </th>
              <th className="text-left px-4 py-3 text-sm font-semibold text-gray-700">
                Segment RFM
              </th>
            </tr>
          </thead>
          <tbody>
            {paginated.map((customer) => (
              <tr
                key={customer.Customer_ID}
                onClick={() => navigate(`/customers/${customer.Customer_ID}`)}
                className="table-row-alt border-b border-odoo-border hover:bg-odoo-hover cursor-pointer"
              >
                <td className="px-4 py-3 text-sm font-semibold text-gray-900">
                  {customer.client_name}
                </td>
                <td className="px-4 py-3">
                  <ProgressBar
                    value={customer.churn_score_percent ?? 0}
                    showLabel={false}
                  />
                  <div className="text-xs text-gray-600 mt-1">
                    {Number.isFinite(customer.churn_score_percent)
                      ? `${customer.churn_score_percent.toFixed(1)}%`
                      : "-"}
                  </div>
                </td>
                <td className="px-4 py-3">
                  <RiskBadge level={customer.risk_level} />
                </td>
                <td className="px-4 py-3 text-sm text-gray-700">
                  {customer.cause_principale || "-"}
                </td>
                <td className="px-4 py-3 text-sm text-gray-700">
                  {customer.action_recommandee || "-"}
                </td>
                <td className="px-4 py-3">
                  <PriorityBadge priority={customer.priorite_action} />
                </td>
                <td className="px-4 py-3">
                  <RFMBadge
                    segment={customer.rfm_segment}
                    colorKey={customer.rfm_segment_color}
                  />
                </td>
              </tr>
            ))}
            {paginated.length === 0 && (
              <tr>
                <td colSpan={7} className="px-4 py-6 text-center text-gray-500">
                  Aucun client ne correspond à vos filtres.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between">
        <div className="text-sm text-gray-600">
          Page {page} sur {totalPages}
        </div>
        <div className="flex items-center gap-2">
          <button
            className="px-3 py-2 border border-odoo-border rounded-lg text-sm disabled:opacity-40"
            disabled={page === 1}
            onClick={() => setPage((prev) => Math.max(1, prev - 1))}
          >
            Précédent
          </button>
          {Array.from({ length: totalPages }, (_, index) => index + 1).map(
            (pageNumber) => (
              <button
                key={pageNumber}
                onClick={() => setPage(pageNumber)}
                className={`px-3 py-2 rounded-lg text-sm ${
                  pageNumber === page
                    ? "bg-odoo-purple text-white"
                    : "border border-odoo-border hover:bg-odoo-light"
                }`}
              >
                {pageNumber}
              </button>
            ),
          )}
          <button
            className="px-3 py-2 border border-odoo-border rounded-lg text-sm disabled:opacity-40"
            disabled={page === totalPages}
            onClick={() => setPage((prev) => Math.min(totalPages, prev + 1))}
          >
            Suivant
          </button>
        </div>
      </div>
    </div>
  );
}
