import React, { useEffect, useState } from "react";
import { Briefcase, Building2, CheckCircle2, Plus, Search, Users } from "lucide-react";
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
import { StatCard } from "../candidate/CandidateOverview";
import api from "../../services/api";

export function RecruiterOverview() {
  const [analytics, setAnalytics] = useState(null);
  useEffect(() => {
    api.get("/recruiter/analytics/").then((res) => setAnalytics(res.data)).catch(() => {});
  }, []);

  const kpis = analytics?.kpis || {};
  return (
    <DashboardLayout title="Recruiter Overview" subtitle="Monitor active vacancies, applicant funnel, and skill match insights">
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <StatCard label="Total Jobs Posted" value={kpis.total_jobs_posted ?? 0} icon={Briefcase} />
          <StatCard label="Active Vacancies" value={kpis.active_vacancies ?? 0} icon={CheckCircle2} />
          <StatCard label="Total Applications" value={kpis.total_applications ?? 0} icon={Users} />
          <StatCard label="Shortlisted" value={kpis.shortlisted_candidates ?? 0} icon={CheckCircle2} />
          <StatCard label="Rejected" value={kpis.rejected_applications ?? 0} icon={Briefcase} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-slate-900 mb-3">Applications per Job Posting</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics?.jobs_performance || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="title" tick={{ fontSize: 10 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="applications" fill="#0d9488" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="shortlisted" fill="#0284c7" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-slate-900 mb-3">Applicant Skill Distribution</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics?.candidate_skills || []} layout="vertical" margin={{ left: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                  <YAxis dataKey="skill" type="category" width={110} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#059669" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function RecruiterCompanyPage() {
  const [data, setData] = useState(null);
  const [msg, setMsg] = useState("");
  useEffect(() => {
    api.get("/recruiter/company/").then((res) => setData(res.data)).catch(() => {});
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    await api.patch("/recruiter/company/", {
      company_name: data.company.name,
      industry: data.company.industry,
      company_size: data.company.company_size,
      headquarters_location: data.company.headquarters_location,
      website: data.company.website,
      description: data.company.description,
      job_title: data.job_title,
    });
    setMsg("Employer profile updated.");
  };

  return (
    <DashboardLayout title="Company Profile" subtitle="Manage your organization details and verification status">
      {!data ? (
        <div className="text-sm text-slate-500">Loading employer profile...</div>
      ) : (
        <form onSubmit={handleSave} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm max-w-2xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2 font-bold text-slate-900">
              <Building2 className="w-5 h-5 text-teal-600" /> {data.company.name}
            </div>
            <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${data.company.is_verified ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-amber-50 text-amber-800 border border-amber-200"}`}>
              {data.company.is_verified ? "Verified Employer" : "Pending Verification"}
            </span>
          </div>
          {msg && <div className="p-3 rounded-lg bg-teal-50 text-xs text-teal-800">{msg}</div>}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Company Name</label>
              <input type="text" value={data.company.name} onChange={(e) => setData({ ...data, company: { ...data.company, name: e.target.value } })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Industry</label>
              <input type="text" value={data.company.industry} onChange={(e) => setData({ ...data, company: { ...data.company, industry: e.target.value } })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Headquarters</label>
              <input type="text" value={data.company.headquarters_location} onChange={(e) => setData({ ...data, company: { ...data.company, headquarters_location: e.target.value } })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Your Job Title</label>
              <input type="text" value={data.job_title} onChange={(e) => setData({ ...data, job_title: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Company Description</label>
            <textarea rows={3} value={data.company.description} onChange={(e) => setData({ ...data, company: { ...data.company, description: e.target.value } })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold">
            Save Company Info
          </button>
        </form>
      )}
    </DashboardLayout>
  );
}

export function RecruiterJobsPage() {
  const [jobs, setJobs] = useState([]);
  const [form, setForm] = useState({
    title: "",
    category: "Data & Analytics",
    location: "Bengaluru",
    work_mode: "hybrid",
    employment_type: "full_time",
    experience_min: 0,
    experience_max: 3,
    salary_min: 600000,
    salary_max: 1200000,
    required_skills_csv: "Python, SQL, Power BI",
    preferred_skills_csv: "Communication",
    description: "",
  });

  const loadJobs = () => api.get("/recruiter/jobs/").then((res) => setJobs(res.data || [])).catch(() => {});
  useEffect(() => { loadJobs(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    await api.post("/recruiter/jobs/", {
      ...form,
      required_skills: form.required_skills_csv.split(",").map((s) => s.trim()).filter(Boolean),
      preferred_skills: form.preferred_skills_csv.split(",").map((s) => s.trim()).filter(Boolean),
    });
    setForm({ ...form, title: "", description: "" });
    loadJobs();
  };

  const toggleActive = async (job) => {
    await api.patch(`/recruiter/jobs/${job.id}/`, { is_active: !job.is_active });
    loadJobs();
  };

  return (
    <DashboardLayout title="Job Postings" subtitle="Create, publish, and manage your company's open positions">
      <div className="space-y-6">
        <form onSubmit={handleCreate} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
          <h2 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
            <Plus className="w-4 h-4 text-teal-600" /> Post New Job Vacancy
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="Job Title (e.g. Data Analyst)" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} placeholder="Category" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} placeholder="Location" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <select value={form.work_mode} onChange={(e) => setForm({ ...form, work_mode: e.target.value })} className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white">
              <option value="hybrid">Hybrid</option>
              <option value="remote">Remote</option>
              <option value="onsite">On-site</option>
            </select>
            <input value={form.required_skills_csv} onChange={(e) => setForm({ ...form, required_skills_csv: e.target.value })} placeholder="Required skills (comma separated)" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input value={form.preferred_skills_csv} onChange={(e) => setForm({ ...form, preferred_skills_csv: e.target.value })} placeholder="Preferred skills (comma separated)" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          </div>
          <textarea required rows={2} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="Job description & responsibilities..." className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold">
            Publish Vacancy
          </button>
        </form>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Title</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3">Required Skills</th>
                <th className="px-4 py-3">Applicants</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {jobs.map((j) => (
                <tr key={j.id}>
                  <td className="px-4 py-3 font-medium text-slate-900">{j.title}</td>
                  <td className="px-4 py-3 text-slate-600">{j.location}</td>
                  <td className="px-4 py-3 text-xs text-slate-600">{j.required_skills?.join(", ")}</td>
                  <td className="px-4 py-3 font-semibold text-teal-700">{j.applications_count}</td>
                  <td className="px-4 py-3 text-xs capitalize">{j.status} ({j.is_active ? "Active" : "Inactive"})</td>
                  <td className="px-4 py-3">
                    <button onClick={() => toggleActive(j)} className="text-xs font-semibold text-teal-700 hover:underline">
                      {j.is_active ? "Deactivate" : "Reactivate"}
                    </button>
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

export function RecruiterApplicantsPage() {
  const [apps, setApps] = useState([]);
  const loadApps = () => api.get("/recruiter/applicants/").then((res) => setApps(res.data || [])).catch(() => {});
  useEffect(() => { loadApps(); }, []);

  const updateStatus = async (appId, status) => {
    await api.patch(`/recruiter/applicants/${appId}/`, { status });
    loadApps();
  };

  return (
    <DashboardLayout title="Applicants Pipeline" subtitle="Review candidate compatibility, consented resumes, and shortlist talent">
      <div className="space-y-4">
        {apps.map((a) => (
          <div key={a.application_id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h3 className="text-base font-bold text-slate-900">{a.candidate_name}</h3>
                <div className="text-xs text-slate-500">
                  Applied for <strong>{a.job_title}</strong> | {a.candidate_email} | {a.experience_years} yrs exp
                </div>
              </div>
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-700 border border-teal-200">
                  {a.compatibility_score}% Match
                </span>
                <select
                  value={a.status}
                  onChange={(e) => updateStatus(a.application_id, e.target.value)}
                  className="px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs bg-white font-medium"
                >
                  <option value="applied">Applied</option>
                  <option value="under_review">Under Review</option>
                  <option value="shortlisted">Shortlisted</option>
                  <option value="interview">Interview Scheduled</option>
                  <option value="offered">Offered</option>
                  <option value="rejected">Rejected</option>
                </select>
              </div>
            </div>
            <div className="mt-3 flex flex-wrap gap-1.5">
              {(a.skills || []).map((s) => (
                <span key={s} className="px-2 py-0.5 rounded bg-slate-50 border border-slate-200 text-xs text-slate-700">{s}</span>
              ))}
            </div>
            {a.resume_summary && (
              <div className="mt-3 p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-600">
                <strong>Resume Classification:</strong> {a.resume_summary.predicted_role}
              </div>
            )}
          </div>
        ))}
        {apps.length === 0 && (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
            No applicants received yet.
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}

export function RecruiterCandidateSearchPage() {
  const [skill, setSkill] = useState("");
  const [candidates, setCandidates] = useState([]);

  const search = (q = skill) => {
    api.get("/recruiter/candidates/", { params: q ? { skill: q } : {} }).then((res) => setCandidates(res.data || [])).catch(() => {});
  };
  useEffect(() => { search(); }, []);

  return (
    <DashboardLayout title="Consented Candidate Search" subtitle="Discover candidates who opted into recruiter search visibility">
      <div className="space-y-5">
        <form onSubmit={(e) => { e.preventDefault(); search(); }} className="flex gap-2 max-w-md">
          <div className="flex-1 flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-300 bg-white">
            <Search className="w-4 h-4 text-slate-400" />
            <input value={skill} onChange={(e) => setSkill(e.target.value)} placeholder="Filter by skill (e.g. Python, React)" className="w-full text-sm focus:outline-none" />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">Search</button>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {candidates.map((c) => (
            <div key={c.candidate_id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-teal-600 text-white text-xs font-bold flex items-center justify-center">
                  {c.initials}
                </div>
                <div>
                  <div className="font-bold text-slate-900 text-sm">{c.full_name}</div>
                  <div className="text-xs text-slate-500">{c.headline || c.target_role} | {c.location}</div>
                </div>
              </div>
              <div className="mt-3 text-xs text-slate-600">
                Readiness Score: <strong>{c.career_readiness_score}%</strong> | {c.experience_years} yrs exp
              </div>
              <div className="mt-2.5 flex flex-wrap gap-1">
                {(c.skills || []).slice(0, 8).map((sk) => (
                  <span key={sk} className="px-2 py-0.5 rounded bg-slate-50 border border-slate-200 text-xs text-slate-700">{sk}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
