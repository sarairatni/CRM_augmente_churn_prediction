import React from "react";
import { useLocation } from "react-router-dom";

const breadcrumbLabel = (path) => {
  if (path.startsWith("/customers")) return "Clients";
  if (path.startsWith("/dashboard")) return "Tableau de bord";
  return "Accueil";
};

export default function Navbar() {
  const location = useLocation();

  return (
    <header className="bg-white border-b border-odoo-border px-8 py-4 flex items-center justify-between">
      <div>
        <div className="text-xs text-gray-500 uppercase tracking-wide">
          CRM Augmenté
        </div>
        <div className="text-lg font-semibold text-odoo-text">
          <span className="text-gray-400">CRM Augmenté</span>
          <span className="mx-2 text-gray-300">/</span>
          {breadcrumbLabel(location.pathname)}
        </div>
      </div>
      <div className="text-sm text-gray-500">Vue Odoo CRM</div>
    </header>
  );
}
