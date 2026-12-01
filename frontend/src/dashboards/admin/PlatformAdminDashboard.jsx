import React, { useEffect, useState } from "react";
import { Building2, CheckSquare, FileText, ShieldAlert, Users } from "lucide-react";
import DashboardLayout from "../../layouts/DashboardLayout";
import { StatCard } from "../candidate/CandidateOverview";
import api from "../../services/api";

export function PlatformAdminOverview() {
  const [analytics, setAnalytics] = useState(null);
  useEffect(() => {
    api.get("/admin/analytics/").then((res) => setAnalytics(res.data)).catch(() => {});
  }, []);
  const k = analytics?.kpis || {};
  return (
    <DashboardLayout title="Platform Operations Overview" subtitle="Daily moderation, employer verification, and platform activity monitoring">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Users" value={k.total_users ?? 0} icon={Users} />
        <StatCard label="Active Candidates" value={k.active_candidates ?? 0} icon={Users} />
        <StatCard label="Approved Jobs" value={k.approved_jobs ?? 0} icon={CheckSquare} />
        <StatCard label="Total Applications" value={k.total_applications ?? 0} icon={FileText} />
      </div>
    </DashboardLayout>
  );
}

export function EmployerVerificationPage() {
  const [employers, setEmployers] = useState([]);
  const load = () => api.get("/admin/employers/").then((res) => setEmployers(res.data || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const toggleVerify = async (comp) => {
    await api.patch(`/admin/employers/${comp.id}/`, { is_verified: !comp.is_verified });
    load();
  };

  return (
    <DashboardLayout title="Employer Verification" subtitle="Verify employer organizations before approving job postings">
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
            <tr>
              <th className="px-4 py-3">Company</th>
              <th className="px-4 py-3">Industry</th>
              <th className="px-4 py-3">Location</th>
              <th className="px-4 py-3">Jobs</th>
              <th className="px-4 py-3">Verification</th>
              <th className="px-4 py-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {employers.map((c) => (
              <tr key={c.id}>
                <td className="px-4 py-3 font-medium text-slate-900 flex items-center gap-2">
                  <Building2 className="w-4 h-4 text-slate-400" /> {c.name}
                </td>
                <td className="px-4 py-3 text-slate-600 text-xs">{c.industry}</td>
                <td className="px-4 py-3 text-slate-600 text-xs">{c.headquarters_location}</td>
                <td className="px-4 py-3 text-slate-700">{c.jobs_count}</td>
                <td className="px-4 py-3 text-xs">
                  <span className={`px-2 py-0.5 rounded-full font-semibold ${c.is_verified ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-800"}`}>
                    {c.is_verified ? "Verified" : "Unverified"}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <button onClick={() => toggleVerify(c)} className="text-xs font-semibold text-teal-700 hover:underline">
                    {c.is_verified ? "Revoke" : "Verify"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </DashboardLayout>
  );
}

export function JobModerationPage() {
  const [data, setData] = useState({ jobs: [], reports: [] });
  const load = () => api.get("/admin/jobs-moderation/").then((res) => setData(res.data || { jobs: [], reports: [] })).catch(() => {});
  useEffect(() => { load(); }, []);

  const moderate = async (jobId, status) => {
    await api.patch(`/admin/jobs-moderation/${jobId}/`, { status });
    load();
  };

  return (
    <DashboardLayout title="Job & Content Moderation" subtitle="Approve, reject, or close job postings and review flagged reports">
      <div className="space-y-6">
        {data.reports?.length > 0 && (
          <div className="bg-white rounded-xl border border-amber-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-amber-900 flex items-center gap-1.5 mb-3">
              <ShieldAlert className="w-4 h-4" /> Reported Job Postings ({data.reports.length})
            </h2>
            <div className="space-y-2">
              {data.reports.map((r) => (
                <div key={r.id} className="p-3 rounded-lg bg-amber-50/60 border border-amber-200 text-xs flex justify-between">
                  <div><strong>{r.job_title}</strong> — {r.reason} (by {r.reporter_email})</div>
                  <span className="capitalize font-semibold">{r.status}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Job Title</th>
                <th className="px-4 py-3">Company</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data.jobs.map((j) => (
                <tr key={j.id}>
                  <td className="px-4 py-3 font-medium text-slate-900">{j.title}</td>
                  <td className="px-4 py-3 text-slate-600 text-xs">{j.company_name}</td>
                  <td className="px-4 py-3 text-slate-600 text-xs">{j.category}</td>
                  <td className="px-4 py-3 text-xs capitalize font-semibold">{j.status}</td>
                  <td className="px-4 py-3 flex gap-2 text-xs">
                    <button onClick={() => moderate(j.id, "approved")} className="text-emerald-700 font-semibold hover:underline">Approve</button>
                    <button onClick={() => moderate(j.id, "rejected")} className="text-rose-700 font-semibold hover:underline">Reject</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function SupportRequestsPage() {
  const [items, setItems] = useState([]);
  const load = () => api.get("/support/").then((res) => setItems(res.data || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const resolve = async (id) => {
    await api.patch(`/support/${id}/`, { status: "resolved", resolution_notes: "Reviewed and resolved by Platform Admin." });
    load();
  };

  return (
    <DashboardLayout title="Support & Moderation Queue" subtitle="Resolve user support requests and account inquiries">
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
        {items.map((s) => (
          <div key={s.id} className="p-4 rounded-lg border border-slate-200 flex items-center justify-between gap-4">
            <div>
              <div className="font-bold text-sm text-slate-900">{s.subject}</div>
              <div className="text-xs text-slate-500">{s.requester_name} ({s.requester_email}) | Status: {s.status}</div>
              <p className="text-xs text-slate-600 mt-1">{s.description}</p>
            </div>
            {s.status !== "resolved" && (
              <button onClick={() => resolve(s.id)} className="px-3 py-1.5 rounded-lg bg-teal-600 text-white text-xs font-semibold">
                Mark Resolved
              </button>
            )}
          </div>
        ))}
        {items.length === 0 && <div className="text-sm text-slate-500">No open support requests.</div>}
      </div>
    </DashboardLayout>
  );
}
