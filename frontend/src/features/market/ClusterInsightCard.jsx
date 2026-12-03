import React from "react";
import SkillChip from "../../components/ui/SkillChip";

export default function ClusterInsightCard({ cluster }) {
  return (
    <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
      <div className="flex items-center justify-between gap-2">
        <h3 className="text-sm font-bold text-slate-900">{cluster.cluster_label}</h3>
        <span className="text-xs font-semibold text-teal-700">{cluster.size_count} roles</span>
      </div>
      <p className="mt-1.5 text-xs text-slate-600">{cluster.summary_text}</p>
      <div className="mt-3 flex flex-wrap gap-1">
        {(cluster.top_skills || []).map((sk) => (
          <SkillChip key={sk} name={sk} />
        ))}
      </div>
    </div>
  );
}
