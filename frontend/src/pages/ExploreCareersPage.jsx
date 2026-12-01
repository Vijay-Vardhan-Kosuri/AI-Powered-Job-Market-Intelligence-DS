import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, Compass, Search, TrendingUp } from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import { formatSalary } from "../components/JobCard";
import api from "../services/api";

export default function ExploreCareersPage() {
  const [roles, setRoles] = useState([]);
  const [search, setSearch] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    api
      .get("/public/job-roles/")
      .then((res) => setRoles(res.data || []))
      .catch(() => {});
  }, []);

  const categories = [...new Set(roles.map((r) => r.category))];
  const filtered = roles.filter((r) => {
    const matchCat = !selectedCategory || r.category === selectedCategory;
    const matchSearch =
      !search.trim() ||
      r.title.toLowerCase().includes(search.toLowerCase()) ||
      r.core_skills?.some((s) => s.toLowerCase().includes(search.toLowerCase()));
    return matchCat && matchSearch;
  });

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      <div className="bg-white border-b border-slate-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-2 text-xs font-semibold text-teal-700 uppercase tracking-wider">
            <Compass className="w-4 h-4" />
            Career Taxonomy & Tracks
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 mt-1">
            Explore Careers & Standardized Roles
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Compare salary ranges, experience requirements, and core skill expectations across {roles.length} roles.
          </p>

          <div className="mt-5 flex flex-col sm:flex-row gap-3">
            <div className="flex-1 flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-300 bg-white">
              <Search className="w-4 h-4 text-slate-400" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by role title or skill..."
                className="w-full text-sm focus:outline-none"
              />
            </div>
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
            >
              <option value="">All Categories</option>
              {categories.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 flex-1 w-full">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filtered.map((role) => (
            <div
              key={role.id}
              className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[11px] font-semibold uppercase tracking-wider text-teal-700">
                      {role.category}
                    </span>
                    <h3 className="text-lg font-bold text-slate-900 mt-0.5">{role.title}</h3>
                  </div>
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                    <TrendingUp className="w-3 h-3" /> {role.demand_index}
                  </span>
                </div>

                <p className="mt-2 text-xs text-slate-600 leading-relaxed">{role.description}</p>

                <div className="mt-3 text-xs text-slate-700 space-y-1">
                  <div><strong>Salary Benchmark:</strong> {formatSalary(role.avg_salary_min, role.avg_salary_max)}</div>
                  <div><strong>Experience:</strong> {role.experience_min}-{role.experience_max} years</div>
                  {role.cluster_label && (
                    <div><strong>Skill Cluster:</strong> {role.cluster_label}</div>
                  )}
                </div>

                <div className="mt-3 flex flex-wrap gap-1.5">
                  {role.core_skills?.slice(0, 6).map((s) => (
                    <span key={s} className="px-2 py-0.5 rounded text-xs bg-slate-50 text-slate-700 border border-slate-200">
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
                <button
                  onClick={() => navigate(`/jobs?q=${encodeURIComponent(role.title)}`)}
                  className="text-xs font-semibold text-teal-700 hover:text-teal-800 inline-flex items-center gap-1"
                >
                  View Matching Jobs <ArrowRight className="w-3.5 h-3.5" />
                </button>
                <button
                  onClick={() => navigate(`/dashboard/candidate/skill-gap?roleId=${role.id}`)}
                  className="text-xs font-medium text-slate-600 hover:text-slate-900"
                >
                  Check Skill Gap
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <Footer />
    </div>
  );
}
