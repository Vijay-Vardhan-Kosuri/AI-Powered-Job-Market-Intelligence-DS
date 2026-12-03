import React from "react";
import { AlertCircle, CheckCircle2, Info, X } from "lucide-react";

const STYLES = {
  info: "bg-teal-50 border-teal-200 text-teal-800",
  error: "bg-rose-50 border-rose-200 text-rose-700",
  success: "bg-emerald-50 border-emerald-200 text-emerald-800",
};

const ICONS = { info: Info, error: AlertCircle, success: CheckCircle2 };

export default function AlertBanner({ type = "info", message, onClose }) {
  if (!message) return null;
  const Icon = ICONS[type] || Info;
  return (
    <div className={`p-3 rounded-lg border text-xs flex items-center justify-between gap-2 ${STYLES[type] || STYLES.info}`}>
      <div className="flex items-center gap-2">
        <Icon className="w-4 h-4 shrink-0" />
        <span>{message}</span>
      </div>
      {onClose && (
        <button type="button" onClick={onClose} aria-label="Dismiss alert">
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
