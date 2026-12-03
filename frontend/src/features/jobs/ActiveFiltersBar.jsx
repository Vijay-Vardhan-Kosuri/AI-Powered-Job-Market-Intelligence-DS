import React from "react";
import { X } from "lucide-react";

export default function ActiveFiltersBar({ filters = {}, onClearKey }) {
  const entries = Object.entries(filters).filter(([, v]) => v !== "" && v !== null && v !== undefined && v !== "date");
  if (entries.length === 0) return null;
  return (
    <div className="flex flex-wrap items-center gap-2 text-xs">
      <span className="text-slate-500 font-medium">Active filters:</span>
      {entries.map(([key, val]) => (
        <button
          key={key}
          type="button"
          onClick={() => onClearKey?.(key)}
          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-teal-50 text-teal-800 border border-teal-200"
        >
          <span>{key}: {val}</span>
          <X className="w-3 h-3" />
        </button>
      ))}
    </div>
  );
}
