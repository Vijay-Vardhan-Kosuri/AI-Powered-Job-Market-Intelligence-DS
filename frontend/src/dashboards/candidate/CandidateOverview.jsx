import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Award,
  Bookmark,
  Briefcase,
  Compass,
  Download,
  FileSearch,
  Target,
  TrendingUp,
} from "lucide-react";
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

export function StatCard({ label, value, subtext, icon: Icon }) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-500">{label}</span>
        {Icon && (
          <span className="w-8 h-8 rounded-lg bg-teal-50 text-teal-700 flex items-center justify-center">
            <Icon className="w-4 h-4" />
          </span>
        )}
      </div>
      <div className="mt-2 text-2xl font-bold text-slate-900">{value}</div>
      {subtext && <div className="mt-1 text-xs text-slate-500">{subtext}</div>}
    </div>
  );
}

export function CandidateOverview() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/candidate/dashboard/")
      .then((res) => setSummary(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handleDownloadPdf = async () => {
    try {
      const res = await api.get("/candidate/report/download/", { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = "CareerScope_Career_Report.pdf";
      a.click();
      window.URL.revokeObjectURL(url);
    } catch {
      // handled silently
    }
  };

  return (
    <DashboardLayout
      title="Candidate Overview"
      subtitle="Track your resume analysis, skill readiness, recommendations, and applications"
    >
      {loading ? (
        <div className="text-sm text-slate-500">Loading your career metrics...</div>
      ) : (
        <div className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3 bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
            <div>
              <div className="text-sm font-bold text-slate-900">
                Career Readiness Score: {summary?.career_readiness_score ?? 0}%
              </div>
              <div className="text-xs text-slate-500">
                Predicted Career Track: {summary?.predicted_role || "Upload a resume to classify"}
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Link
                to="/dashboard/candidate/resume"
                className="px-3.5 py-2 rounded-lg text-xs font-semibold border border-slate-300 bg-white hover:bg-slate-50 text-slate-700"
              >
                Analyze Resume
              </Link>
              <button
                onClick={handleDownloadPdf}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-teal-600 hover:bg-teal-700 text-white"
              >
                <Download className="w-3.5 h-3.5" />
                Download PDF Report
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              label="Profile Completion"
              value={`${summary?.profile_completion_pct ?? 0}%`}
              subtext={`Resume: ${summary?.resume_analysis_status || "Pending"}`}
              icon={FileSearch}
            />
            <StatCard
              label="Extracted & Verified Skills"
              value={summary?.total_extracted_skills ?? 0}
              subtext={`${summary?.missing_skills_count ?? 0} key gaps identified`}
              icon={Award}
            />
            <StatCard
              label="Avg Role Compatibility"
              value={`${summary?.average_job_compatibility ?? 0}%`}
              subtext={`${summary?.recommended_roles_count ?? 0} matched tracks`}
              icon={Compass}
            />
            <StatCard
              label="Jobs Pipeline"
              value={`${summary?.applied_jobs_count ?? 0} Applied`}
              subtext={`${summary?.saved_jobs_count ?? 0} saved opportunities`}
              icon={Briefcase}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-base font-bold text-slate-900">Top Recommended Roles</h2>
                <Link to="/dashboard/candidate/recommendations" className="text-xs font-semibold text-teal-700 hover:underline">
                  View Breakdown
                </Link>
              </div>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={summary?.top_recommended_roles || []} layout="vertical" margin={{ left: 30 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <YAxis dataKey="role_title" type="category" width={140} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="compatibility_score" fill="#0d9488" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-base font-bold text-slate-900 flex items-center gap-1.5">
                  <Target className="w-4 h-4 text-teal-600" /> Priority Missing Skills
                </h2>
                <Link to="/dashboard/candidate/learning" className="text-xs font-semibold text-teal-700 hover:underline">
                  Start Learning
                </Link>
              </div>
              {summary?.missing_skills?.length > 0 ? (
                <div className="space-y-2">
                  {summary.missing_skills.map((sk) => (
                    <div key={sk} className="px-3 py-2 rounded-lg bg-amber-50/70 border border-amber-200 text-xs font-medium text-amber-900">
                      {sk}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500">No critical gaps detected for your top matched role.</p>
              )}
              <div className="mt-4 pt-3 border-t border-slate-100 flex justify-between text-xs">
                <Link to="/dashboard/candidate/saved" className="text-slate-600 hover:text-teal-700 inline-flex items-center gap-1">
                  <Bookmark className="w-3.5 h-3.5" /> Saved ({summary?.saved_jobs_count ?? 0})
                </Link>
                <Link to="/dashboard/candidate/progress" className="text-slate-600 hover:text-teal-700 inline-flex items-center gap-1">
                  <TrendingUp className="w-3.5 h-3.5" /> Progress
                </Link>
              </div>
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}

export function CandidateProfilePage() {
  const [profile, setProfile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    api.get("/candidate/profile/").then((res) => setProfile(res.data)).catch(() => {});
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMsg("");
    try {
      const res = await api.patch("/candidate/profile/", profile);
      setProfile(res.data);
      setMsg("Profile saved successfully.");
    } catch {
      setMsg("Failed to save profile.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <DashboardLayout title="My Profile" subtitle="Keep your academic and career details updated">
      {!profile ? (
        <div className="text-sm text-slate-500">Loading profile...</div>
      ) : (
        <form onSubmit={handleSave} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4 max-w-3xl">
          <div className="flex items-center justify-between border-b border-slate-100 pb-4">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-full bg-teal-600 text-white font-bold flex items-center justify-center">
                {profile.initials}
              </div>
              <div>
                <div className="font-bold text-slate-900">{profile.full_name}</div>
                <div className="text-xs text-slate-500">{profile.email} | Completion: {profile.profile_completion_pct}%</div>
              </div>
            </div>
          </div>

          {msg && <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800">{msg}</div>}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
              <input
                type="text"
                value={profile.full_name || ""}
                onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Headline</label>
              <input
                type="text"
                value={profile.headline || ""}
                onChange={(e) => setProfile({ ...profile, headline: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Location</label>
              <input
                type="text"
                value={profile.location || ""}
                onChange={(e) => setProfile({ ...profile, location: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Target Role</label>
              <input
                type="text"
                value={profile.target_role_name || ""}
                onChange={(e) => setProfile({ ...profile, target_role_name: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Degree</label>
              <input
                type="text"
                value={profile.degree || ""}
                onChange={(e) => setProfile({ ...profile, degree: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Field of Study</label>
              <input
                type="text"
                value={profile.field_of_study || ""}
                onChange={(e) => setProfile({ ...profile, field_of_study: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Graduation Year</label>
              <input
                type="number"
                value={profile.graduation_year || ""}
                onChange={(e) => setProfile({ ...profile, graduation_year: Number(e.target.value) })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Experience (Years)</label>
              <input
                type="number"
                step="0.5"
                value={profile.experience_years ?? 0}
                onChange={(e) => setProfile({ ...profile, experience_years: Number(e.target.value) })}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Bio / Career Summary</label>
            <textarea
              rows={3}
              value={profile.bio || ""}
              onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
            />
          </div>

          <button
            type="submit"
            disabled={saving}
            className="px-5 py-2.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold"
          >
            {saving ? "Saving..." : "Save Profile"}
          </button>
        </form>
      )}
    </DashboardLayout>
  );
}
