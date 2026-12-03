import React from "react";

const TONE_CLASSES = {
  success: "bg-emerald-50 text-emerald-700 border-emerald-200",
  warning: "bg-amber-50 text-amber-800 border-amber-200",
  danger: "bg-rose-50 text-rose-700 border-rose-200",
  info: "bg-teal-50 text-teal-700 border-teal-200",
  neutral: "bg-slate-100 text-slate-700 border-slate-200",
};

export default function StatusBadge({ label, tone = "neutral" }) {
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${TONE_CLASSES[tone] || TONE_CLASSES.neutral}`}>
      {label}
    </span>
  );
}
