import React from "react";
import SkillChip from "../../components/ui/SkillChip";

export default function CompatibilityBreakdownCard({ recommendation }) {
  if (!recommendation) return null;
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <h3 className="text-base font-bold text-slate-900">{recommendation.role_title}</h3>
        <span className="text-lg font-bold text-teal-700">{recommendation.compatibility_score}%</span>
      </div>
      <div className="mt-3 flex flex-wrap gap-1.5">
        {(recommendation.matched_skills || []).map((sk) => (
          <SkillChip key={sk} name={sk} variant="matched" />
        ))}
        {(recommendation.missing_required_skills || []).map((sk) => (
          <SkillChip key={sk} name={sk} variant="missing" />
        ))}
      </div>
    </div>
  );
}
