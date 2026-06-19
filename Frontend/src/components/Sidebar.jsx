import React from "react";
import { Link, useLocation } from "react-router-dom";

const UsersIcon = ({ className }) => (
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
      d="M16 14a4 4 0 10-8 0m8 0a4 4 0 01-8 0m8 0h1a3 3 0 013 3v2H4v-2a3 3 0 013-3h1"
    />
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      d="M12 7a3 3 0 100-6 3 3 0 000 6z"
    />
  </svg>
);

const DashboardIcon = ({ className }) => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    className={className}
    aria-hidden="true"
  >
    <path strokeLinecap="round" strokeLinejoin="round" d="M4 13h6v7H4v-7z" />
    <path strokeLinecap="round" strokeLinejoin="round" d="M14 4h6v16h-6V4z" />
    <path strokeLinecap="round" strokeLinejoin="round" d="M4 4h6v6H4V4z" />
  </svg>
);

const navItems = [
  { path: "/customers", label: "Clients", icon: UsersIcon },
  { path: "/dashboard", label: "Tableau de bord", icon: DashboardIcon },
];

export default function Sidebar() {
  const location = useLocation();
  const logoUrl = new URL("../../assets/CRM_logo.png", import.meta.url).href;

  return (
    <aside className="w-60 bg-white border-r border-odoo-border flex flex-col">
      <div className="p-6 border-b border-odoo-border">
        <img
          src={logoUrl}
          alt="CRM Augmenté"
          className="h-14 w-auto object-contain"
        />
        <div className="text-xs text-gray-500">Vue 360° & Prédictions</div>
      </div>
      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => {
          const active = location.pathname.startsWith(item.path);
          const Icon = item.icon;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg font-medium transition-colors ${
                active
                  ? "bg-odoo-purple text-white"
                  : "text-gray-700 hover:bg-odoo-light"
              }`}
            >
              <Icon className="w-5 h-5" />
              {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="p-4 border-t border-odoo-border text-xs text-gray-500">
        CRM Augmenté • v1.0
      </div>
    </aside>
  );
}
