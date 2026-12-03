import React from "react";

export default function ConfirmBar({ prompt, confirmLabel = "Confirm", onConfirm, onCancel }) {
  return (
    <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 flex items-center justify-between gap-3 text-xs">
      <span className="font-medium text-amber-900">{prompt}</span>
      <div className="flex items-center gap-2">
        <button type="button" onClick={onCancel} className="px-2.5 py-1 rounded border border-slate-300 bg-white text-slate-700">
          Cancel
        </button>
        <button type="button" onClick={onConfirm} className="px-2.5 py-1 rounded bg-teal-600 text-white font-semibold">
          {confirmLabel}
        </button>
      </div>
    </div>
  );
}
