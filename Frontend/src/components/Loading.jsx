import React from "react";

export default function Loading() {
  return (
    <div className="flex items-center justify-center h-full min-h-[400px]">
      <div className="text-center">
        <div className="w-12 h-12 border-4 border-odoo-border border-t-odoo-purple rounded-full animate-spin mx-auto" />
        <p className="mt-4 text-gray-600 font-medium">
          Chargement des données...
        </p>
      </div>
    </div>
  );
}
