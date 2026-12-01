import React, { useEffect, useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { AlertTriangle, CheckCircle2, Compass, RefreshCw, Target } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import DashboardLayout from "../../layouts/DashboardLayout";
import api from "../../services/api";

export function CandidateRecommendationsPage() {
  const [recs, setRecs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadRecs = () => {
    setLoading(true);
    api
      .get("/recommendations/")
      .then((res) => setRecs(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadRecs();
  }, []);

  const handleRecalculate = async () => {
    setRefreshing(true);
    try {
      const res = await api.post("/recommendations/");
      setRecs(res.data || []);
    } finally {
      setRefreshing(false);
    }
  };

  return (
    <DashboardLayout
      title="Career Recommendations"
      subtitle="Explainable weighted compatibility scores calculated from your profile and resume"
    >
      <div className="space-y-5">
        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm flex flex-wrap items-center justify-between gap-3">
          <div className="text-xs text-slate-600">
            Scores combine required skills, preferred skills, TF-IDF cosine similarity, experience, and education. Not a guarantee of employment.
          </div>
          <button
            onClick={handleRecalculate}
            disabled={refreshing}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? "animate-spin" : ""}`} />
            {refreshing ? "Recalculating..." : "Recalculate Matches"}
          </button>
        </div>

        {loading ? (
          <div className="text-sm text-slate-500">Computing career matches...</div>
        ) : (
          <div className="space-y-4">
            {recs.map((rec) => (
              <div key={rec.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <span className="text-[11px] font-semibold uppercase text-teal-700">
                      {rec.category} {rec.cluster_label ? `| ${rec.cluster_label}` : ""}
                    </span>
                    <h3 className="text-lg font-bold text-slate-900 mt-0.5 flex items-center gap-2">
                      <Compass className="w-4 h-4 text-teal-600" />
                      {rec.role_title}
                    </h3>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-teal-700">{rec.compatibility_score}%</div>
                    <div className="text-[11px] text-slate-500">Compatibility Score</div>
                  </div>
                </div>

                <div className="mt-4 grid grid-cols-2 sm:grid-cols-5 gap-2 text-xs">
                  <div className="p-2 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Required Skills</div>
                    <div className="font-bold text-slate-900">{rec.breakdown?.required_skill_score}%</div>
                  </div>
                  <div className="p-2 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Preferred Skills</div>
                    <div className="font-bold text-slate-900">{rec.breakdown?.preferred_skill_score}%</div>
                  </div>
                  <div className="p-2 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Text Similarity</div>
                    <div className="font-bold text-slate-900">{rec.breakdown?.text_similarity_score}%</div>
                  </div>
                  <div className="p-2 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Experience Fit</div>
                    <div className="font-bold text-slate-900">{rec.breakdown?.experience_score}%</div>
                  </div>
                  <div className="p-2 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-slate-500">Education Fit</div>
                    <div className="font-bold text-slate-900">{rec.breakdown?.education_score}%</div>
                  </div>
                </div>

                <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                  <div>
                    <div className="font-semibold text-emerald-700 mb-1.5 flex items-center gap-1">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Matched Skills
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {(rec.matched_skills?.length ? rec.matched_skills : ["None yet"]).map((s) => (
                        <span key={s} className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-200">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div>
                    <div className="font-semibold text-amber-700 mb-1.5 flex items-center gap-1">
                      <AlertTriangle className="w-3.5 h-3.5" /> Missing Required Skills
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {(rec.missing_required_skills?.length ? rec.missing_required_skills : ["None"]).map((s) => (
                        <span key={s} className="px-2 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className="text-slate-600">
                    {(rec.explanation?.reasons || []).join(" ")}
                  </span>
                  <div className="flex items-center gap-3">
                    <Link
                      to={`/dashboard/candidate/skill-gap?roleId=${rec.role_id}`}
                      className="font-semibold text-teal-700 hover:underline"
                    >
                      Skill Gap Report
                    </Link>
                    <Link
                      to={`/dashboard/candidate/learning?roleId=${rec.role_id}`}
                      className="font-semibold text-teal-700 hover:underline"
                    >
                      Learning Roadmap
                    </Link>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}

export function CandidateSkillGapPage() {
  const [searchParams] = useSearchParams();
  const [roles, setRoles] = useState([]);
  const [selectedRoleId, setSelectedRoleId] = useState(searchParams.get("roleId") || "");
  const [gap, setGap] = useState(null);

  useEffect(() => {
    api.get("/public/job-roles/").then((res) => setRoles(res.data || [])).catch(() => {});
  }, []);

  useEffect(() => {
    const params = selectedRoleId ? { role_id: selectedRoleId } : {};
    api.get("/skill-gap/", { params }).then((res) => setGap(res.data)).catch(() => {});
  }, [selectedRoleId]);

  const chartData = gap
    ? [
        { category: "Possessed", count: gap.existing_skills?.length || 0 },
        { category: "Missing Required", count: gap.missing_required_skills?.length || 0 },
        { category: "Missing Optional", count: gap.missing_optional_skills?.length || 0 },
      ]
    : [];

  return (
    <DashboardLayout
      title="Skill Gap Analysis"
      subtitle="Compare your current skills against any target job role"
    >
      <div className="space-y-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <Target className="w-5 h-5 text-teal-600" />
            <div>
              <div className="text-sm font-bold text-slate-900">
                Target Role: {gap?.target_role?.title || "Select a role"}
              </div>
              <div className="text-xs text-slate-500">
                Role Skill Coverage: {gap?.readiness_percentage ?? 0}%
              </div>
            </div>
          </div>

          <select
            value={selectedRoleId || gap?.target_role?.id || ""}
            onChange={(e) => setSelectedRoleId(e.target.value)}
            className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
          >
            {roles.map((r) => (
              <option key={r.id} value={r.id}>{r.title} ({r.category})</option>
            ))}
          </select>
        </div>

        {gap && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h2 className="text-sm font-bold text-slate-900 mb-3">Skill Coverage Comparison</h2>
              <div className="h-60">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="category" tick={{ fontSize: 12 }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#0d9488" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-3">
                <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
                  <div
                    className="bg-teal-600 h-2.5 rounded-full"
                    style={{ width: `${Math.min(100, gap.readiness_percentage)}%` }}
                  />
                </div>
                <div className="text-xs text-slate-600 mt-1.5">
                  {gap.readiness_percentage}% of benchmark skills covered
                </div>
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
              <div>
                <h3 className="text-xs font-semibold uppercase text-emerald-700 mb-2">
                  Skills You Possess ({gap.existing_skills?.length || 0})
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {(gap.existing_skills || []).map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-md text-xs bg-emerald-50 text-emerald-800 border border-emerald-200">
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-xs font-semibold uppercase text-amber-700 mb-2">
                  Missing Required Skills ({gap.missing_required_skills?.length || 0})
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {(gap.missing_required_skills?.length ? gap.missing_required_skills : ["None"]).map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-md text-xs bg-amber-50 text-amber-800 border border-amber-200">
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-xs font-semibold uppercase text-slate-600 mb-2">
                  Optional / High-Demand Differentiators
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {(gap.missing_optional_skills || []).map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-md text-xs bg-slate-100 text-slate-700 border border-slate-200">
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div className="pt-2">
                <Link
                  to={`/dashboard/candidate/learning?roleId=${gap.target_role?.id}`}
                  className="inline-block px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold"
                >
                  Generate Personalized Learning Path
                </Link>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
