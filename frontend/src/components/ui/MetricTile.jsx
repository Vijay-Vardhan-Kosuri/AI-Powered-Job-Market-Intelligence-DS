import React from "react";

export default function MetricTile({ label, value, caption }) {
  return (
    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200">
      <div className="text-xs font-medium text-slate-500">{label}</div>
      <div className="text-xl font-bold text-slate-900 mt-1">{value}</div>
      {caption && <div className="text-[11px] text-slate-500 mt-0.5">{caption}</div>}
    </div>
  );
}
