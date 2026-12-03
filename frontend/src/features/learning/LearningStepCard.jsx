import React from "react";
import StatusBadge from "../../components/ui/StatusBadge";

const TONE_MAP = {
  completed: "success",
  currently_learning: "warning",
  not_started: "neutral",
};

export default function LearningStepCard({ step, onStatusChange }) {
  return (
    <div className="p-4 rounded-xl bg-white border border-slate-200 flex items-center justify-between gap-3">
      <div>
        <div className="text-xs text-teal-700 font-semibold">Step {step.sequence}</div>
        <div className="text-sm font-bold text-slate-900">{step.skill_name}</div>
        <div className="text-xs text-slate-500">~{step.estimated_hours} hrs estimate</div>
      </div>
      <div className="flex items-center gap-2">
        <StatusBadge label={(step.status || "not_started").replace("_", " ")} tone={TONE_MAP[step.status] || "neutral"} />
        {onStatusChange && (
          <button
            type="button"
            onClick={() => onStatusChange(step.skill_id, "completed")}
            className="px-2.5 py-1 rounded-lg bg-teal-600 text-white text-xs font-semibold"
          >
            Complete
          </button>
        )}
      </div>
    </div>
  );
}
