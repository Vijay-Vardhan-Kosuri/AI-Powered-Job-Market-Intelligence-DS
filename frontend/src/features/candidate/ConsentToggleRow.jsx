import React from "react";

export default function ConsentToggleRow({ title, description, enabled, onToggle }) {
  return (
    <div className="flex items-center justify-between p-4 rounded-lg border border-slate-200 bg-white">
      <div>
        <div className="text-sm font-semibold text-slate-900">{title}</div>
        <div className="text-xs text-slate-500">{description}</div>
      </div>
      <button
        type="button"
        onClick={onToggle}
        className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${enabled ? "bg-teal-600 text-white" : "bg-slate-200 text-slate-700"}`}
      >
        {enabled ? "Enabled" : "Disabled"}
      </button>
    </div>
  );
}
