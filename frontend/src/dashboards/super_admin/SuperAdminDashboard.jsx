import React, { useEffect, useState } from "react";
import {
  Activity,
  BarChart3,
  Briefcase,
  Building2,
  Cpu,
  FileSearch,
  GraduationCap,
  Lock,
  Play,
  Shield,
  Sliders,
  Users,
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
import { StatCard } from "../candidate/CandidateOverview";
import api from "../../services/api";

export function SuperAdminOverview() {
  const [data, setData] = useState(null);
  useEffect(() => {
    api.get("/admin/analytics/").then((res) => setData(res.data)).catch(() => {});
  }, []);

  const k = data?.kpis || {};
  return (
    <DashboardLayout
      title="Super Admin Command Center"
      subtitle="Full platform governance, RBAC oversight, ML orchestration, and system analytics"
    >
      <div className="space-y-6">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <StatCard label="Total Users" value={k.total_users ?? 0} subtext={`${k.active_candidates ?? 0} active candidates`} icon={Users} />
          <StatCard label="Recruiters & Orgs" value={k.registered_recruiters ?? 0} subtext={`${k.registered_institutions ?? 0} institutions`} icon={Building2} />
          <StatCard label="Job Postings" value={k.total_job_postings ?? 0} subtext={`${k.total_applications ?? 0} applications`} icon={Briefcase} />
          <StatCard label="Resume Analyses" value={k.resume_analyses ?? 0} subtext={`Health: ${k.system_health || "OK"}`} icon={FileSearch} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-slate-900 mb-3">Most Recommended Career Roles</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.most_recommended_roles || []} layout="vertical" margin={{ left: 30 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                  <YAxis dataKey="role" type="category" width={130} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="avg_compatibility" fill="#0d9488" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-slate-900 mb-3">Most Demanded Skills</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.most_demanded_skills || []} layout="vertical" margin={{ left: 25 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis dataKey="name" type="category" width={120} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="market_demand_score" fill="#0284c7" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function AdminUsersPage() {
  const [users, setUsers] = useState([]);
  const [form, setForm] = useState({ full_name: "", email: "", password: "ChangeMe@2026", role: "candidate" });
  const [msg, setMsg] = useState("");

  const load = () => api.get("/admin/users/").then((res) => setUsers(res.data || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setMsg("");
    try {
      await api.post("/admin/users/", form);
      setForm({ full_name: "", email: "", password: "ChangeMe@2026", role: "candidate" });
      setMsg("User created successfully.");
      load();
    } catch (err) {
      setMsg(err.response?.data?.message || "Failed to create user.");
    }
  };

  const toggleActive = async (u) => {
    setMsg("");
    try {
      await api.patch(`/admin/users/${u.id}/`, { is_active: !u.is_active });
      load();
    } catch (err) {
      setMsg(err.response?.data?.message || "Action blocked by RBAC policy.");
    }
  };

  return (
    <DashboardLayout title="User Management" subtitle="Create, update, activate, and deactivate platform accounts across all roles">
      <div className="space-y-6">
        {msg && <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800">{msg}</div>}

        <form onSubmit={handleCreate} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm grid grid-cols-1 sm:grid-cols-5 gap-3">
          <input required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} placeholder="Full Name" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <input required type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="Email" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <input required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} placeholder="Initial Password" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white">
            <option value="candidate">Student / Candidate</option>
            <option value="recruiter">Recruiter / Employer</option>
            <option value="institution_admin">Institution Admin</option>
            <option value="career_counselor">Career Counselor</option>
            <option value="market_analyst">Market Analyst</option>
            <option value="platform_admin">Platform Admin</option>
          </select>
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">Create User</button>
        </form>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">User</th>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="px-4 py-3">
                    <div className="font-medium text-slate-900">{u.full_name}</div>
                    <div className="text-xs text-slate-500">{u.email}</div>
                  </td>
                  <td className="px-4 py-3 text-xs capitalize font-medium">{u.primary_role_code.replace(/_/g, " ")}</td>
                  <td className="px-4 py-3 text-xs">
                    <span className={`px-2 py-0.5 rounded-full font-semibold ${u.is_active ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"}`}>
                      {u.is_active ? "Active" : "Deactivated"}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs">
                    {u.is_protected_super_admin ? (
                      <span className="text-slate-400 font-medium">Protected Root</span>
                    ) : (
                      <button onClick={() => toggleActive(u)} className="font-semibold text-teal-700 hover:underline">
                        {u.is_active ? "Deactivate" : "Activate"}
                      </button>
                    )}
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

export function RbacMatrixPage() {
  const [rbac, setRbac] = useState({ roles: [], permissions: [] });
  const [msg, setMsg] = useState("");
  const load = () => api.get("/admin/rbac/").then((res) => setRbac(res.data || { roles: [], permissions: [] })).catch(() => {});
  useEffect(() => { load(); }, []);

  const togglePerm = async (roleCode, permCode, currentlyHas) => {
    setMsg("");
    try {
      await api.post("/admin/rbac/", { role_code: roleCode, permission_code: permCode, grant: !currentlyHas });
      load();
    } catch (err) {
      setMsg(err.response?.data?.message || "Cannot modify protected role permission.");
    }
  };

  return (
    <DashboardLayout title="Role & Permission Matrix" subtitle="Configure fine-grained RBAC authorizations across all 7 platform roles">
      <div className="space-y-4">
        {msg && <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-800">{msg}</div>}
        <div className="bg-white rounded-xl border border-slate-200 overflow-x-auto shadow-sm">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 font-semibold text-slate-600">
              <tr>
                <th className="px-3 py-3 sticky left-0 bg-slate-50">Permission</th>
                {rbac.roles.map((r) => (
                  <th key={r.code} className="px-3 py-3 text-center whitespace-nowrap">{r.name}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {rbac.permissions.map((p) => (
                <tr key={p.code} className="hover:bg-slate-50">
                  <td className="px-3 py-2.5 font-medium text-slate-800 sticky left-0 bg-white">
                    <div>{p.name}</div>
                    <div className="text-[10px] text-slate-400">{p.code}</div>
                  </td>
                  {rbac.roles.map((r) => {
                    const has = r.permissions.includes(p.code);
                    return (
                      <td key={r.code} className="px-3 py-2.5 text-center">
                        <input
                          type="checkbox"
                          checked={has}
                          disabled={r.code === "super_admin"}
                          onChange={() => togglePerm(r.code, p.code, has)}
                          className="accent-teal-600 w-4 h-4 cursor-pointer"
                        />
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function AdminInstitutionsPage() {
  const [institutions, setInstitutions] = useState([]);
  const [form, setForm] = useState({ name: "", code: "", location: "", domain: "" });

  const load = () => api.get("/institutions/").then((res) => setInstitutions(res.data || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    await api.post("/institutions/", form);
    setForm({ name: "", code: "", location: "", domain: "" });
    load();
  };

  return (
    <DashboardLayout title="Institution Management" subtitle="Onboard and manage partner educational institutions">
      <div className="space-y-6">
        <form onSubmit={handleAdd} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm grid grid-cols-1 sm:grid-cols-5 gap-3">
          <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Institution Name" className="sm:col-span-2 px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <input required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} placeholder="Code (e.g. IITD)" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <input value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} placeholder="Location" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">Add Institution</button>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {institutions.map((inst) => (
            <div key={inst.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex items-center justify-between">
              <div>
                <div className="font-bold text-slate-900 flex items-center gap-2">
                  <GraduationCap className="w-4 h-4 text-teal-600" /> {inst.name}
                </div>
                <div className="text-xs text-slate-500 mt-1">Code: {inst.code} | {inst.location} | {inst.student_count} students</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}

export function MLManagementPage() {
  const [data, setData] = useState({ models: [], training_history: [] });
  const [algorithm, setAlgorithm] = useState("logistic_regression");
  const [testSize, setTestSize] = useState(0.25);
  const [training, setTraining] = useState(false);
  const [msg, setMsg] = useState("");

  const load = () => api.get("/ml/models/").then((res) => setData(res.data || { models: [], training_history: [] })).catch(() => {});
  useEffect(() => { load(); }, []);

  const triggerTraining = async (e) => {
    e.preventDefault();
    setTraining(true);
    setMsg("");
    try {
      const res = await api.post("/ml/models/", { algorithm, test_size: Number(testSize) });
      setMsg(`Trained ${res.data.version} (${res.data.algorithm}) — Held-out Accuracy: ${(res.data.accuracy * 100).toFixed(1)}%, F1: ${(res.data.f1_score * 100).toFixed(1)}%`);
      load();
    } catch (err) {
      setMsg(err.response?.data?.message || "Training failed or requires Super Admin privileges.");
    } finally {
      setTraining(false);
    }
  };

  return (
    <DashboardLayout title="ML Model Management & Evaluation" subtitle="Train resume classifiers on held-out test splits and inspect evaluation metrics">
      <div className="space-y-6">
        <form onSubmit={triggerTraining} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-end gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Algorithm</label>
            <select value={algorithm} onChange={(e) => setAlgorithm(e.target.value)} className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white">
              <option value="logistic_regression">TF-IDF + Logistic Regression</option>
              <option value="random_forest">TF-IDF + Random Forest</option>
              <option value="multinomial_nb">TF-IDF + Multinomial Naive Bayes</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Held-out Test Split</label>
            <input type="number" step="0.05" min="0.15" max="0.4" value={testSize} onChange={(e) => setTestSize(e.target.value)} className="w-28 px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          </div>
          <button type="submit" disabled={training} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold">
            <Play className="w-4 h-4" /> {training ? "Training..." : "Train & Evaluate Model"}
          </button>
        </form>

        {msg && <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800">{msg}</div>}

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
          <div className="px-5 py-3 border-b border-slate-200 font-bold text-sm text-slate-900 flex items-center gap-2">
            <Cpu className="w-4 h-4 text-teal-600" /> Registered Model Versions & Held-Out Metrics
          </div>
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Model</th>
                <th className="px-4 py-3">Version</th>
                <th className="px-4 py-3">Algorithm</th>
                <th className="px-4 py-3">Accuracy</th>
                <th className="px-4 py-3">Precision</th>
                <th className="px-4 py-3">Recall</th>
                <th className="px-4 py-3">F1-Score</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data.models.map((m) => (
                <tr key={m.id}>
                  <td className="px-4 py-3 font-medium text-slate-900">{m.name}</td>
                  <td className="px-4 py-3 font-mono text-xs">{m.version}</td>
                  <td className="px-4 py-3 text-xs">{m.algorithm}</td>
                  <td className="px-4 py-3 font-semibold text-teal-700">{m.accuracy !== null ? `${(m.accuracy * 100).toFixed(1)}%` : "--"}</td>
                  <td className="px-4 py-3 text-xs">{m.precision_score !== null ? `${(m.precision_score * 100).toFixed(1)}%` : "--"}</td>
                  <td className="px-4 py-3 text-xs">{m.recall_score !== null ? `${(m.recall_score * 100).toFixed(1)}%` : "--"}</td>
                  <td className="px-4 py-3 text-xs">{m.f1_score !== null ? `${(m.f1_score * 100).toFixed(1)}%` : "--"}</td>
                  <td className="px-4 py-3 text-xs capitalize">{m.is_active ? "Active" : m.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {data.training_history?.[0]?.confusion_matrix?.labels && (
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm overflow-x-auto">
            <h3 className="text-sm font-bold text-slate-900 mb-2">
              Latest Confusion Matrix ({data.training_history[0].model_version} — {data.training_history[0].test_size} held-out test samples)
            </h3>
            <table className="text-xs border-collapse">
              <thead>
                <tr>
                  <th className="p-2 border border-slate-200 bg-slate-50">Actual \ Pred</th>
                  {data.training_history[0].confusion_matrix.labels.map((lbl) => (
                    <th key={lbl} className="p-2 border border-slate-200 bg-slate-50">{lbl}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.training_history[0].confusion_matrix.matrix.map((row, idx) => (
                  <tr key={idx}>
                    <td className="p-2 border border-slate-200 font-semibold bg-slate-50">
                      {data.training_history[0].confusion_matrix.labels[idx]}
                    </td>
                    {row.map((val, cidx) => (
                      <td key={cidx} className={`p-2 border border-slate-200 text-center ${idx === cidx ? "bg-teal-50 font-bold text-teal-800" : ""}`}>
                        {val}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}

export function SystemConfigPage() {
  const [cfg, setCfg] = useState({ configurations: [], modules: [] });
  const [msg, setMsg] = useState("");
  const load = () => api.get("/admin/config/").then((res) => setCfg(res.data || { configurations: [], modules: [] })).catch(() => {});
  useEffect(() => { load(); }, []);

  const updateConfig = async (key, value) => {
    await api.put("/admin/config/", { key, value });
    setMsg(`Updated ${key} = ${value}`);
    load();
  };

  const toggleModule = async (mod) => {
    await api.put("/admin/config/", { module_key: mod.module_key, is_enabled: !mod.is_enabled });
    load();
  };

  return (
    <DashboardLayout title="System Configuration & Module Controls" subtitle="Configure recommendation weights, security thresholds, and platform modules">
      <div className="space-y-6">
        {msg && <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800">{msg}</div>}

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-sm font-bold text-slate-900 flex items-center gap-1.5 mb-4">
            <Sliders className="w-4 h-4 text-teal-600" /> Recommendation & System Parameters
          </h2>
          <div className="space-y-3">
            {cfg.configurations.map((c) => (
              <div key={c.key} className="flex flex-wrap items-center justify-between gap-3 p-3 rounded-lg bg-slate-50 border border-slate-200">
                <div>
                  <div className="text-xs font-bold text-slate-900">{c.key}</div>
                  <div className="text-[11px] text-slate-500">{c.description}</div>
                </div>
                <div className="flex items-center gap-2">
                  <input
                    defaultValue={c.value}
                    onBlur={(e) => {
                      if (e.target.value !== c.value) updateConfig(c.key, e.target.value);
                    }}
                    className="w-28 px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs bg-white"
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-sm font-bold text-slate-900 mb-3">Platform Feature Modules</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {cfg.modules.map((m) => (
              <div key={m.module_key} className="p-3.5 rounded-lg border border-slate-200 flex items-center justify-between">
                <div className="text-sm font-medium text-slate-800">{m.module_name}</div>
                <button
                  onClick={() => toggleModule(m)}
                  className={`px-3 py-1 rounded-lg text-xs font-semibold ${m.is_enabled ? "bg-teal-600 text-white" : "bg-slate-200 text-slate-700"}`}
                >
                  {m.is_enabled ? "Enabled" : "Disabled"}
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function AuditAndSecurityPage({ mode = "audit" }) {
  const [logs, setLogs] = useState([]);
  const [sec, setSec] = useState({ summary: {}, recent_attempts: [] });

  useEffect(() => {
    if (mode === "audit") {
      api.get("/admin/audit-logs/").then((res) => setLogs(res.data || [])).catch(() => {});
    } else {
      api.get("/admin/security/").then((res) => setSec(res.data || { summary: {}, recent_attempts: [] })).catch(() => {});
    }
  }, [mode]);

  if (mode === "security") {
    return (
      <DashboardLayout title="Security Monitoring" subtitle="Monitor authentication attempts, failed logins, and access integrity">
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <StatCard label="Successful Logins" value={sec.summary?.successful_logins_total ?? 0} icon={Lock} />
            <StatCard label="Failed Login Attempts" value={sec.summary?.failed_attempts_total ?? 0} icon={Shield} />
          </div>
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 font-semibold text-slate-600 uppercase">
                <tr>
                  <th className="px-4 py-3">Email</th>
                  <th className="px-4 py-3">IP Address</th>
                  <th className="px-4 py-3">Result</th>
                  <th className="px-4 py-3">Reason</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {sec.recent_attempts.map((a) => (
                  <tr key={a.id}>
                    <td className="px-4 py-2.5 font-medium text-slate-900">{a.email}</td>
                    <td className="px-4 py-2.5 text-slate-600">{a.ip_address || "--"}</td>
                    <td className="px-4 py-2.5">
                      <span className={`px-2 py-0.5 rounded-full font-semibold ${a.success ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"}`}>
                        {a.success ? "Success" : "Failed"}
                      </span>
                    </td>
                    <td className="px-4 py-2.5 text-slate-500">{a.failure_reason || "--"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout title="Audit Logs" subtitle="Immutable trail of administrative, security, and data events">
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
        <table className="w-full text-left text-xs">
          <thead className="bg-slate-50 border-b border-slate-200 font-semibold text-slate-600 uppercase">
            <tr>
              <th className="px-4 py-3">Action</th>
              <th className="px-4 py-3">Actor</th>
              <th className="px-4 py-3">Resource</th>
              <th className="px-4 py-3">IP</th>
              <th className="px-4 py-3">Timestamp</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {logs.map((l) => (
              <tr key={l.id}>
                <td className="px-4 py-2.5 font-semibold text-slate-900 flex items-center gap-1.5">
                  <Activity className="w-3.5 h-3.5 text-teal-600" /> {l.action}
                </td>
                <td className="px-4 py-2.5 text-slate-600">{l.actor_email}</td>
                <td className="px-4 py-2.5 text-slate-600">{l.resource_type} #{l.resource_id}</td>
                <td className="px-4 py-2.5 text-slate-500">{l.ip_address || "--"}</td>
                <td className="px-4 py-2.5 text-slate-500">{new Date(l.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </DashboardLayout>
  );
}
