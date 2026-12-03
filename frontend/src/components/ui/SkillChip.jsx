import React from "react";

export default function SkillChip({ name, variant = "default" }) {
  const cls =
    variant === "matched"
      ? "bg-emerald-50 text-emerald-800 border-emerald-200"
      : variant === "missing"
      ? "bg-amber-50 text-amber-800 border-amber-200"
      : "bg-slate-50 text-slate-700 border-slate-200";
  return <span className={`px-2.5 py-1 rounded-md text-xs font-medium border ${cls}`}>{name}</span>;
}
