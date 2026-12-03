import React from "react";
import StatusBadge from "../../components/ui/StatusBadge";

export default function ModelMetricsRow({ model }) {
  const fmt = (v) => (v !== null && v !== undefined ? `${(Number(v) * 100).toFixed(1)}%` : "--");
  return (
    <tr className="border-b border-slate-100 text-xs">
      <td className="px-4 py-3 font-semibold text-slate-900">{model.name}</td>
      <td className="px-4 py-3 font-mono">{model.version}</td>
      <td className="px-4 py-3">{model.algorithm}</td>
      <td className="px-4 py-3 font-bold text-teal-700">{fmt(model.accuracy)}</td>
      <td className="px-4 py-3">{fmt(model.f1_score)}</td>
      <td className="px-4 py-3">
        <StatusBadge label={model.is_active ? "Active" : model.status} tone={model.is_active ? "success" : "neutral"} />
      </td>
    </tr>
  );
}
