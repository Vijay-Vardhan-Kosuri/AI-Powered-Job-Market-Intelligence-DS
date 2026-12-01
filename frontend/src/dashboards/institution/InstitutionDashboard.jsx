import React, { useEffect, useState } from "react";
import { Award, FileCheck, GraduationCap, Users } from "lucide-react";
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

export function InstitutionOverview() {
  const [data, setData] = useState(null);
  useEffect(() => {
    api.get("/institution/analytics/").then((res) => setData(res.data)).catch(() => {});
  }, []);

  const kpis = data?.kpis || {};
  return (
    <DashboardLayout
      title={`Institution Portal: ${data?.institution_name || "Placement Cell"}`}
      subtitle="Monitor student readiness, skill gaps, and placement progress for your institution"
    >
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Registered Students" value={kpis.total_students ?? 0} icon={Users} />
          <StatCard label="Resumes Uploaded" value={kpis.students_with_resumes ?? 0} icon={FileCheck} />
          <StatCard label="Avg Placement Readiness" value={`${kpis.avg_placement_readiness ?? 0}%`} icon={Award} />
          <StatCard label="Total Job Applications" value={kpis.total_applications ?? 0} icon={GraduationCap} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-slate-900 mb-3">Most Common Student Skills</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.common_skills || []} layout="vertical" margin={{ left: 25 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                  <YAxis dataKey="skill" type="category" width={110} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#0d9488" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-slate-900 mb-3">Skill-Gap Distribution Across Cohort</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.missing_skills || []} layout="vertical" margin={{ left: 25 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                  <YAxis dataKey="skill" type="category" width={110} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="students_missing" fill="#d97706" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function InstitutionStudentsPage() {
  const [students, setStudents] = useState([]);
  const [form, setForm] = useState({ full_name: "", email: "", degree: "B.Tech", field_of_study: "Computer Science", target_role: "Data Analyst" });
  const [msg, setMsg] = useState("");

  const load = () => api.get("/institution/students/").then((res) => setStudents(res.data || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const handleRegister = async (e) => {
    e.preventDefault();
    setMsg("");
    try {
      await api.post("/institution/students/", form);
      setForm({ full_name: "", email: "", degree: "B.Tech", field_of_study: "Computer Science", target_role: "Data Analyst" });
      setMsg("Student registered under your institution.");
      load();
    } catch (err) {
      setMsg(err.response?.data?.message || "Failed to register student.");
    }
  };

  return (
    <DashboardLayout title="Institution Student Directory" subtitle="Register and track students isolated to your institution">
      <div className="space-y-6">
        <form onSubmit={handleRegister} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
          <h2 className="text-sm font-bold text-slate-900">Register New Student</h2>
          {msg && <div className="p-2.5 rounded-lg bg-teal-50 text-xs text-teal-800">{msg}</div>}
          <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
            <input required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} placeholder="Student Full Name" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input required type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="Student Email" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input value={form.degree} onChange={(e) => setForm({ ...form, degree: e.target.value })} placeholder="Degree" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input value={form.target_role} onChange={(e) => setForm({ ...form, target_role: e.target.value })} placeholder="Target Role" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold">
              Register Student
            </button>
          </div>
        </form>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Student</th>
                <th className="px-4 py-3">Academic Track</th>
                <th className="px-4 py-3">Top Recommendation</th>
                <th className="px-4 py-3">Readiness</th>
                <th className="px-4 py-3">Applications</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {students.map((st) => (
                <tr key={st.user_id}>
                  <td className="px-4 py-3">
                    <div className="font-medium text-slate-900">{st.full_name}</div>
                    <div className="text-xs text-slate-500">{st.email}</div>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-600">{st.degree} {st.field_of_study}</td>
                  <td className="px-4 py-3 text-xs text-slate-700">
                    {st.top_recommendation ? `${st.top_recommendation} (${st.top_compatibility}%)` : "Pending analysis"}
                  </td>
                  <td className="px-4 py-3 font-semibold text-teal-700">{st.career_readiness_score}%</td>
                  <td className="px-4 py-3 text-slate-700">{st.applications_count}</td>
                  <td className="px-4 py-3 capitalize text-xs">{st.placement_status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}
