import React from "react";
import ProgressBar from "../../components/ui/ProgressBar";

export default function SkillGapSummaryCard({ gap }) {
  if (!gap) return null;
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
      <div className="text-sm font-bold text-slate-900">{gap.target_role?.title || "Target Role"}</div>
      <ProgressBar value={gap.readiness_percentage} label="Benchmark Skill Coverage" />
      <div className="text-xs text-slate-600">
        Possessed: {gap.existing_skills?.length || 0} | Missing Required: {gap.missing_required_skills?.length || 0}
      </div>
    </div>
  );
}
