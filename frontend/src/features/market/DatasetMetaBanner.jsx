import React from "react";

export default function DatasetMetaBanner({ meta }) {
  if (!meta) return null;
  return (
    <div className="text-xs text-slate-600 bg-white border border-slate-200 rounded-lg px-3.5 py-2 flex flex-wrap items-center gap-2">
      <span><strong>Dataset:</strong> {meta.name}</span>
      <span>| <strong>Period:</strong> {meta.period}</span>
      {meta.is_sample_data && (
        <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200 font-medium">
          Labeled Sample Dataset
        </span>
      )}
    </div>
  );
}
