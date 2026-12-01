import React, { useEffect, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { Bell, BookOpen, CheckCircle2, Clock, ShieldCheck } from "lucide-react";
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
import JobCard from "../../components/JobCard";
import api from "../../services/api";

export function CandidateLearningPage() {
  const [searchParams] = useSearchParams();
  const [roles, setRoles] = useState([]);
  const [roleId, setRoleId] = useState(searchParams.get("roleId") || "");
  const [roadmap, setRoadmap] = useState(null);

  const loadPath = (rid = roleId) => {
    const params = rid ? { role_id: rid } : {};
    api.get("/learning-paths/", { params }).then((res) => setRoadmap(res.data)).catch(() => {});
  };

  useEffect(() => {
    api.get("/public/job-roles/").then((res) => setRoles(res.data || [])).catch(() => {});
    loadPath();
  }, []);

  const updateProgress = async (skillId, status) => {
    await api.post("/learning-progress/", { skill_id: skillId, status });
    loadPath(roleId || roadmap?.target_role_id);
  };

  return (
    <DashboardLayout
      title="Personalized Learning Paths"
      subtitle="Sequenced skill-building steps, resources, and practical project recommendations"
    >
      <div className="space-y-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-900">
              {roadmap?.title || "Career Learning Roadmap"}
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Estimated Total Hours: ~{roadmap?.total_estimated_hours ?? 0} hrs | {roadmap?.duration_disclaimer}
            </p>
          </div>
          <select
            value={roleId || roadmap?.target_role_id || ""}
            onChange={(e) => {
              setRoleId(e.target.value);
              loadPath(e.target.value);
            }}
            className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
          >
            {roles.map((r) => (
              <option key={r.id} value={r.id}>{r.title}</option>
            ))}
          </select>
        </div>

        {roadmap?.steps?.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-600">
            You already cover all benchmark skills for this role. Explore more advanced projects or choose another target role.
          </div>
        ) : (
          <div className="space-y-4">
            {(roadmap?.steps || []).map((step) => (
              <div key={step.skill_id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <span className="text-[11px] font-semibold uppercase text-teal-700">
                      Step {step.sequence} | {step.importance}
                    </span>
                    <h3 className="text-lg font-bold text-slate-900">{step.skill_name}</h3>
                    <div className="text-xs text-slate-500 flex items-center gap-2 mt-0.5">
                      <Clock className="w-3.5 h-3.5" /> {step.duration_note}
                    </div>
                  </div>
                  <div className="flex items-center gap-1.5">
                    {[
                      { code: "not_started", label: "Not Started" },
                      { code: "currently_learning", label: "Currently Learning" },
                      { code: "completed", label: "Completed" },
                    ].map((st) => (
                      <button
                        key={st.code}
                        onClick={() => updateProgress(step.skill_id, st.code)}
                        className={`px-2.5 py-1.5 rounded-lg text-xs font-semibold border transition-colors ${
                          step.status === st.code
                            ? "bg-teal-600 text-white border-teal-600"
                            : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50"
                        }`}
                      >
                        {st.label}
                      </button>
                    ))}
                  </div>
                </div>

                {step.resources?.length > 0 && (
                  <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-3">
                    {step.resources.map((res) => (
                      <div key={res.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs">
                        <div className="flex items-center justify-between">
                          <span className="font-semibold text-slate-900 flex items-center gap-1">
                            <BookOpen className="w-3.5 h-3.5 text-teal-600" /> {res.title}
                          </span>
                          <span className="capitalize px-2 py-0.5 rounded bg-white border border-slate-200 text-slate-600">
                            {res.difficulty_level}
                          </span>
                        </div>
                        <div className="text-slate-500 mt-1">
                          {res.provider} | ~{res.estimated_hours} hrs
                        </div>
                        {res.project_suggestion && (
                          <div className="mt-1.5 text-slate-700">
                            <strong>Project Idea:</strong> {res.project_suggestion}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}

export function CandidateSavedJobsPage() {
  const [jobs, setJobs] = useState([]);
  const navigate = useNavigate();

  const loadSaved = () => {
    api.get("/saved-jobs/").then((res) => setJobs(res.data || [])).catch(() => {});
  };
  useEffect(() => { loadSaved(); }, []);

  const handleToggleSave = async (job) => {
    await api.post(`/saved-jobs/${job.id}/`);
    loadSaved();
  };

  const handleApply = async (job) => {
    await api.post(`/jobs/${job.id}/apply/`, {});
    loadSaved();
  };

  return (
    <DashboardLayout title="Saved Jobs" subtitle="Bookmarked opportunities ready for application">
      {jobs.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
          No saved jobs yet. Browse the Job Portal to bookmark matching roles.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {jobs.map((job) => (
            <JobCard
              key={job.id}
              job={job}
              onViewDetails={(j) => navigate(`/jobs?jobId=${j.id}`)}
              onSave={handleToggleSave}
              onApply={handleApply}
            />
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}

export function CandidateApplicationsPage() {
  const [apps, setApps] = useState([]);
  useEffect(() => {
    api.get("/applications/").then((res) => setApps(res.data || [])).catch(() => {});
  }, []);

  return (
    <DashboardLayout title="My Applications" subtitle="Track statuses and compatibility scores across submitted applications">
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Job Title</th>
                <th className="px-4 py-3">Company</th>
                <th className="px-4 py-3">Compatibility</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Recruiter Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {apps.map((a) => (
                <tr key={a.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-medium text-slate-900">{a.job_title}</td>
                  <td className="px-4 py-3 text-slate-600">{a.company_name}</td>
                  <td className="px-4 py-3 font-semibold text-teal-700">{a.compatibility_score}%</td>
                  <td className="px-4 py-3">
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-teal-50 text-teal-800 border border-teal-200 capitalize">
                      {a.status.replace("_", " ")}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-500">{a.recruiter_notes || "--"}</td>
                </tr>
              ))}
              {apps.length === 0 && (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-center text-sm text-slate-500">
                    You have not applied to any jobs yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function CandidateProgressPage() {
  const [analytics, setAnalytics] = useState(null);
  useEffect(() => {
    api.get("/candidate/analytics/").then((res) => setAnalytics(res.data)).catch(() => {});
  }, []);

  return (
    <DashboardLayout title="Career Progress" subtitle="Monitor skill development and role compatibility growth">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-sm font-bold text-slate-900 mb-3">Learning Activity Breakdown</h2>
          <div className="grid grid-cols-3 gap-3 text-center">
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-xl font-bold text-slate-900">{analytics?.learning_summary?.not_started ?? 0}</div>
              <div className="text-xs text-slate-500">Not Started</div>
            </div>
            <div className="p-3 rounded-lg bg-amber-50 border border-amber-200">
              <div className="text-xl font-bold text-amber-800">{analytics?.learning_summary?.currently_learning ?? 0}</div>
              <div className="text-xs text-amber-700">Learning</div>
            </div>
            <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200">
              <div className="text-xl font-bold text-emerald-800">{analytics?.learning_summary?.completed ?? 0}</div>
              <div className="text-xs text-emerald-700">Completed</div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-sm font-bold text-slate-900 mb-3">Role Compatibility Snapshot</h2>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics?.role_compatibility_chart || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="role" tick={{ fontSize: 10 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="score" fill="#0d9488" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function CandidateNotificationsPage() {
  const [items, setItems] = useState([]);
  const load = () => api.get("/notifications/").then((res) => setItems(res.data?.results || res.data || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const markAllRead = async () => {
    await api.post("/notifications/read/");
    load();
  };

  return (
    <DashboardLayout title="Notifications" subtitle="Updates on applications, counseling, and recommendations">
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
        <div className="flex justify-end">
          <button onClick={markAllRead} className="text-xs font-semibold text-teal-700 hover:underline">
            Mark all as read
          </button>
        </div>
        {items.map((n) => (
          <div key={n.id} className={`p-3.5 rounded-lg border ${n.is_read ? "bg-white border-slate-200" : "bg-teal-50/50 border-teal-200"}`}>
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <Bell className="w-4 h-4 text-teal-600" /> {n.title}
            </div>
            <p className="text-xs text-slate-600 mt-1">{n.message}</p>
          </div>
        ))}
        {items.length === 0 && <div className="text-sm text-slate-500">No notifications yet.</div>}
      </div>
    </DashboardLayout>
  );
}

export function CandidateSettingsConsentPage() {
  const [profile, setProfile] = useState(null);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    api.get("/candidate/profile/").then((res) => setProfile(res.data)).catch(() => {});
  }, []);

  const toggleConsent = async (consentType, currentVal) => {
    await api.put("/consent/", { consent_type: consentType, is_granted: !currentVal });
    const res = await api.get("/candidate/profile/");
    setProfile(res.data);
    setMsg("Privacy & consent preferences updated.");
  };

  return (
    <DashboardLayout title="Settings & Privacy Consent" subtitle="Control resume visibility and recruiter search permissions">
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm max-w-2xl space-y-4">
        <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <ShieldCheck className="w-5 h-5 text-teal-600" /> Consent Management
        </div>
        {msg && <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800">{msg}</div>}
        {profile && (
          <div className="space-y-3">
            <div className="flex items-center justify-between p-4 rounded-lg border border-slate-200">
              <div>
                <div className="text-sm font-semibold text-slate-900">Recruiter Candidate Search Visibility</div>
                <div className="text-xs text-slate-500">Allow verified recruiters to discover your skill profile in search.</div>
              </div>
              <button
                onClick={() => toggleConsent("profile_search_visibility", profile.recruiter_search_consent)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${
                  profile.recruiter_search_consent ? "bg-teal-600 text-white" : "bg-slate-200 text-slate-700"
                }`}
              >
                {profile.recruiter_search_consent ? "Enabled" : "Disabled"}
              </button>
            </div>

            <div className="flex items-center justify-between p-4 rounded-lg border border-slate-200">
              <div>
                <div className="text-sm font-semibold text-slate-900">Resume Summary Visibility to Employers</div>
                <div className="text-xs text-slate-500">Allow employers outside direct applications to view parsed resume summaries.</div>
              </div>
              <button
                onClick={() => toggleConsent("resume_recruiter_visibility", profile.resume_public_consent)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${
                  profile.resume_public_consent ? "bg-teal-600 text-white" : "bg-slate-200 text-slate-700"
                }`}
              >
                {profile.resume_public_consent ? "Enabled" : "Disabled"}
              </button>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
