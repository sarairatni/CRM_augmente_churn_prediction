import React, { useContext, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import html2canvas from "html2canvas";
import { jsPDF } from "jspdf";
import { DataContext } from "../context/DataContext";
import { formatValue } from "../utils/format";
import Loading from "../components/Loading";
import RiskBadge from "../components/RiskBadge";
import RFMBadge from "../components/RFMBadge";
import PriorityBadge from "../components/PriorityBadge";
import ProgressBar from "../components/ProgressBar";

const InfoCard = ({ label, value, icon }) => (
  <div className="odoo-card p-4 transition-all hover:-translate-y-0.5 hover:shadow-md hover:border-odoo-purple">
    <div className="flex items-center gap-2 mb-2 text-odoo-purple">
      {icon}
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
        {label}
      </p>
    </div>
    <p className="text-lg font-semibold text-gray-900">{value}</p>
  </div>
);

const Icon = {
  Cash: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M3 7h18v10H3z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  ),
  Cart: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M6 6h15l-2 9H7z" />
      <circle cx="9" cy="20" r="1.5" />
      <circle cx="17" cy="20" r="1.5" />
    </svg>
  ),
  Clock: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="8" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4l3 2" />
    </svg>
  ),
  Tag: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M3 7l6-4 12 8-6 4z"
      />
      <path strokeLinecap="round" strokeLinejoin="round" d="M9 3v6" />
    </svg>
  ),
  Undo: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M7 7H3v4" />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M3 7a9 9 0 1018 5"
      />
    </svg>
  ),
  Globe: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="9" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M3 12h18" />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M12 3a15 15 0 010 18"
      />
    </svg>
  ),
  Trend: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M3 17l6-6 4 4 7-7"
      />
    </svg>
  ),
  Star: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.3-4.1 5.9-.9L12 3z"
      />
    </svg>
  ),
  Smile: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="9" />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M8 14c1.5 2 6.5 2 8 0"
      />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M9 9h.01M15 9h.01"
      />
    </svg>
  ),
  Price: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M5 7h9a4 4 0 010 8H5z"
      />
      <path strokeLinecap="round" strokeLinejoin="round" d="M5 7v10" />
    </svg>
  ),
  Support: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M4 13v-2a8 8 0 0116 0v2"
      />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M4 13a2 2 0 002 2h1v-4H6a2 2 0 00-2 2z"
      />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M20 13a2 2 0 01-2 2h-1v-4h1a2 2 0 012 2z"
      />
    </svg>
  ),
  Alert: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 3l9 16H3l9-16z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v4m0 4h.01" />
    </svg>
  ),
  Ticket: (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className="w-4 h-4"
      aria-hidden="true"
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M4 9h16v6H4z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M8 9v6M16 9v6" />
    </svg>
  ),
};

const SectionTitle = ({ children }) => (
  <h3 className="text-lg font-bold text-odoo-purple mt-8 mb-4">{children}</h3>
);

const rfmDescriptions = {
  Champion:
    "Clients à forte valeur et très engagés. Priorité maximale pour la fidélisation.",
  Loyal: "Clients réguliers avec une bonne activité. Idéal pour le cross-sell.",
  "À risque": "Clients en perte de vitesse. Action rapide recommandée.",
  Dormant: "Clients inactifs depuis longtemps. Réactivation nécessaire.",
  Nouveau: "Nouveaux clients. À accompagner pour augmenter l’engagement.",
};

export default function Customer360() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { customers, loading, error } = useContext(DataContext);
  const contentRef = useRef(null);
  const [exporting, setExporting] = useState(false);

  const customer = useMemo(
    () => customers.find((item) => String(item.Customer_ID) === String(id)),
    [customers, id],
  );

  const handleExport = async () => {
    if (!contentRef.current) return;
    setExporting(true);
    try {
      const canvas = await html2canvas(contentRef.current, {
        scale: 2,
        backgroundColor: "#FFFFFF",
      });
      const imgData = canvas.toDataURL("image/png");
      const pdf = new jsPDF("p", "mm", "a4");
      const pageWidth = pdf.internal.pageSize.getWidth();
      const pageHeight = pdf.internal.pageSize.getHeight();
      const headerHeight = 18;
      const footerHeight = 8;
      const contentHeight = pageHeight - headerHeight - footerHeight;
      const imgWidth = pageWidth;
      const imgHeight = (canvas.height * imgWidth) / canvas.width;

      let y = 0;
      let page = 1;

      const addHeader = () => {
        pdf.setFillColor(113, 75, 103);
        pdf.rect(0, 0, pageWidth, headerHeight, "F");
        pdf.setTextColor(255, 255, 255);
        pdf.setFontSize(11);
        pdf.text("CRM Augmenté — Fiche Client 360°", 12, 11);
        pdf.setFontSize(9);
        pdf.text(`Client : ${customer.client_name}`, 12, 16);
        pdf.text(new Date().toLocaleDateString("fr-FR"), pageWidth - 40, 16);
      };

      const addFooter = (pageNumber) => {
        pdf.setTextColor(120, 120, 120);
        pdf.setFontSize(8);
        pdf.text(`Page ${pageNumber} • Confidentiel`, 12, pageHeight - 4);
      };

      while (y < imgHeight) {
        if (page > 1) pdf.addPage();
        addHeader();
        pdf.addImage(imgData, "PNG", 0, headerHeight - y, imgWidth, imgHeight);
        addFooter(page);
        y += contentHeight;
        page += 1;
      }

      pdf.save(`fiche_client_${customer.Customer_ID}.pdf`);
    } finally {
      setExporting(false);
    }
  };

  if (loading) return <Loading />;
  if (error) return <div className="p-6 text-red-600">{error}</div>;
  if (!customer)
    return <div className="p-6 text-gray-600">Client introuvable.</div>;

  return (
    <div className="p-6">
      <button
        onClick={() => navigate("/customers")}
        className="no-print mb-6 px-4 py-2 text-odoo-purple font-medium hover:bg-odoo-light rounded-lg"
      >
        ← Retour à la liste
      </button>

      <div ref={contentRef} className="space-y-6">
        <div className="odoo-card p-6 flex items-start justify-between gap-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              {customer.client_name}
            </h1>
            <p className="text-gray-600 mt-1">
              ID client : {customer.Customer_ID}
            </p>
            <div className="flex flex-wrap items-center gap-3 mt-4">
              <RFMBadge
                segment={customer.rfm_segment}
                colorKey={customer.rfm_segment_color}
              />
              {customer.loyalty_member && (
                <span className="odoo-badge bg-yellow-100 text-yellow-800">
                  ★ Fidélité
                </span>
              )}
              <span className="odoo-badge bg-odoo-light text-gray-700">
                Ancienneté :{" "}
                {formatValue(customer.account_age_months, { precision: 0 })}{" "}
                mois
              </span>
            </div>
          </div>
          <button
            data-html2canvas-ignore="true"
            className="no-print px-4 py-2 bg-odoo-purple text-white rounded-lg font-semibold"
            onClick={handleExport}
            disabled={exporting}
          >
            {exporting ? "Export en cours..." : "Exporter en PDF"}
          </button>
        </div>

        <SectionTitle>Comportement d'achat</SectionTitle>
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          <InfoCard
            label="Ticket moyen"
            value={formatValue(customer.avg_order_value)}
            icon={Icon.Cash}
          />
          <InfoCard
            label="Total commandes"
            value={formatValue(customer.total_orders, { precision: 0 })}
            icon={Icon.Cart}
          />
          <InfoCard
            label="Jours depuis achat"
            value={formatValue(customer.days_since_last_purchase, {
              precision: 0,
            })}
            icon={Icon.Clock}
          />
          <InfoCard
            label="Usage promotions"
            value={formatValue(customer.discount_usage_rate)}
            icon={Icon.Tag}
          />
          <InfoCard
            label="Taux retours"
            value={formatValue(customer.return_rate)}
            icon={Icon.Undo}
          />
        </div>

        <SectionTitle>Engagement digital</SectionTitle>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <InfoCard
            label="Navigation / semaine"
            value={formatValue(customer.browsing_frequency_per_week)}
            icon={Icon.Globe}
          />
          <InfoCard
            label="Abandon panier"
            value={formatValue(customer.cart_abandonment_rate)}
            icon={Icon.Cart}
          />
          <InfoCard
            label="Score avis"
            value={formatValue(customer.product_review_score_avg)}
            icon={Icon.Star}
          />
          <InfoCard
            label="Score engagement"
            value={formatValue(customer.engagement_score)}
            icon={Icon.Trend}
          />
          <InfoCard
            label="Score satisfaction"
            value={formatValue(customer.satisfaction_score)}
            icon={Icon.Smile}
          />
          <InfoCard
            label="Sensibilité prix"
            value={formatValue(customer.price_sensitivity_index)}
            icon={Icon.Price}
          />
          <InfoCard
            label="Tickets support"
            value={formatValue(customer.customer_support_tickets, {
              precision: 0,
            })}
            icon={Icon.Support}
          />
        </div>

        <SectionTitle>Analyse du churn</SectionTitle>
        <div className="odoo-card p-6">
          <div className="mb-4">
            <p className="text-sm font-semibold text-gray-600 mb-2">
              Score de churn
            </p>
            <ProgressBar
              value={customer.churn_score_percent ?? 0}
              showLabel
              height="h-3"
            />
          </div>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
            <InfoCard
              label="Score churn brut"
              value={formatValue(customer.churn_score)}
              icon={Icon.Trend}
            />
            <div className="odoo-card p-4">
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
                Niveau de risque
              </p>
              <RiskBadge level={customer.risk_level} />
            </div>
            <InfoCard
              label="Prédiction churn"
              value={
                customer.prediction_churn
                  ? String(customer.prediction_churn)
                  : "-"
              }
              icon={Icon.Alert}
            />
            <InfoCard
              label="Churn historique"
              value={customer.churned ? "Oui" : "Non"}
              icon={Icon.Ticket}
            />
          </div>
        </div>

        {customer.cause_principale && (
          <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
            <p className="text-xs font-semibold text-orange-700 uppercase tracking-wide mb-1">
              Cause principale
            </p>
            <p className="text-orange-900 font-semibold">
              {customer.cause_principale}
            </p>
          </div>
        )}

        {customer.commentaire_client && (
          <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded italic">
            <p className="text-xs font-semibold text-blue-700 uppercase tracking-wide mb-1">
              Voix du client
            </p>
            <p className="text-blue-900">“{customer.commentaire_client}”</p>
          </div>
        )}

        <div className="grid grid-cols-2 lg:grid-cols-3 gap-4">
          <InfoCard
            label="Type de commentaire"
            value={customer.commentaire_type || "-"}
          />
        </div>

        {customer.resume_ia && (
          <div className="bg-purple-50 border-l-4 border-odoo-purple p-4 rounded">
            <p className="text-xs font-semibold text-odoo-purple uppercase tracking-wide mb-1">
              🤖 Résumé IA
            </p>
            <p className="text-gray-800">{customer.resume_ia}</p>
          </div>
        )}

        <SectionTitle>Segment RFM</SectionTitle>
        <div className="odoo-card p-6">
          <div className="flex items-center gap-4 mb-4">
            <span
              className="odoo-badge text-white"
              style={{
                backgroundColor:
                  customer.rfm_segment_color === "champion"
                    ? "#714B67"
                    : customer.rfm_segment_color === "loyal"
                      ? "#1F7AE0"
                      : customer.rfm_segment_color === "at-risk"
                        ? "#F97316"
                        : customer.rfm_segment_color === "dormant"
                          ? "#6B7280"
                          : "#16A34A",
              }}
            >
              {customer.rfm_segment}
            </span>
            <div className="text-sm text-gray-600">
              R: {customer.rfm_score.R} / F: {customer.rfm_score.F} / M:{" "}
              {customer.rfm_score.M}
            </div>
          </div>
          <p className="text-gray-700">
            {rfmDescriptions[customer.rfm_segment]}
          </p>
        </div>

        <SectionTitle>Recommandation</SectionTitle>
        <div className="odoo-card p-6 border-l-4 border-odoo-purple">
          <div className="flex items-start gap-4">
            <span className="text-2xl"></span>
            <div className="flex-1">
              <p className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-2">
                Action recommandée
              </p>
              <p className="text-lg font-semibold text-gray-900 mb-4">
                {customer.action_recommandee || "-"}
              </p>
              <PriorityBadge priority={customer.priorite_action} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
