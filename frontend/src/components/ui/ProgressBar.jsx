import React from "react";

export default function ProgressBar({ value = 0, label = "" }) {
  const clamped = Math.max(0, Math.min(100, Number(value) || 0));
  return (
    <div>
      {label && (
        <div className="flex justify-between text-xs font-medium text-slate-700 mb-1">
          <span>{label}</span>
          <span>{clamped}%</span>
        </div>
      )}
      <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
        <div className="h-2.5 bg-teal-600 rounded-full transition-all" style={{ width: `${clamped}%` }} />
      </div>
    </div>
  );
}
