import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { BarChart3, Layers, MapPin, TrendingUp } from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import api from "../services/api";

const LINE_COLORS = ["#0d9488", "#0284c7", "#059669", "#d97706", "#4f46e5"];

export default function CareerInsightsPage({ initialTab = "overview" }) {
  const [data, setData] = useState(null);
  const [industry, setIndustry] = useState("");
  const [location, setLocation] = useState("");
  const [loading, setLoading] = useState(true);

  const loadData = (ind = industry, loc = location) => {
    setLoading(true);
    api
      .get("/public/market-intelligence/", {
        params: {
          ...(ind ? { industry: ind } : {}),
          ...(loc ? { location: loc } : {}),
        },
      })
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadData();
  }, []);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      <div className="bg-white border-b border-slate-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <div className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-teal-700">
                <BarChart3 className="w-4 h-4" />
                {initialTab === "trends" ? "Skill Demand & Trends" : "Job Market Intelligence"}
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 mt-1">
                {initialTab === "trends"
                  ? "Skill Trends & Emerging Capabilities"
                  : "Career Insights & Market Intelligence"}
              </h1>
              {data?.dataset_meta && (
                <p className="text-xs text-slate-500 mt-1.5">
                  <strong>Dataset:</strong> {data.dataset_meta.name} |{" "}
                  <strong>Period:</strong> {data.dataset_meta.period} |{" "}
                  <strong>Source:</strong> {data.dataset_meta.source}{" "}
                  {data.dataset_meta.is_sample_data && (
                    <span className="ml-1 px-2 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200 font-medium">
                      Labeled Sample Dataset
                    </span>
                  )}
                </p>
              )}
            </div>

            <div className="flex flex-wrap gap-2">
              <select
                value={industry}
                onChange={(e) => {
                  setIndustry(e.target.value);
                  loadData(e.target.value, location);
                }}
                className="px-3 py-2 rounded-lg border border-slate-300 text-xs bg-white text-slate-700"
              >
                <option value="">All Industries</option>
                {(data?.filters?.industries || []).map((ind) => (
                  <option key={ind} value={ind}>{ind}</option>
                ))}
              </select>
              <select
                value={location}
                onChange={(e) => {
                  setLocation(e.target.value);
                  loadData(industry, e.target.value);
                }}
                className="px-3 py-2 rounded-lg border border-slate-300 text-xs bg-white text-slate-700"
              >
                <option value="">All Locations</option>
                {(data?.filters?.locations || []).map((loc) => (
                  <option key={loc} value={loc}>{loc}</option>
                ))}
              </select>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 flex-1 w-full space-y-6">
        {loading && !data ? (
          <div className="text-sm text-slate-500">Loading market intelligence charts...</div>
        ) : (
          <>
            {/* Row 1: Top 10 Demanded Skills & Skill Demand Over Time */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="text-base font-bold text-slate-900 mb-1">Top 10 Demanded Skills</h2>
                <p className="text-xs text-slate-500 mb-4">Cumulative postings volume across stored market records</p>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.top_skills || []} layout="vertical" margin={{ left: 30, right: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" tick={{ fontSize: 11 }} />
                      <YAxis dataKey="skill" type="category" width={115} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="postings" fill="#0d9488" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="text-base font-bold text-slate-900 mb-1">Skill Demand Over Time</h2>
                <p className="text-xs text-slate-500 mb-4">Monthly postings trend for leading skills</p>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data?.time_series || []}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="period" tick={{ fontSize: 11 }} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                      {(data?.time_series_skills || []).map((sk, idx) => (
                        <Line
                          key={sk}
                          type="monotone"
                          dataKey={sk}
                          stroke={LINE_COLORS[idx % LINE_COLORS.length]}
                          strokeWidth={2}
                          dot={{ r: 3 }}
                        />
                      ))}
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* Row 2: Job Openings by Category & Demand by Location */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="text-base font-bold text-slate-900 mb-1">Job Openings & Salary by Category</h2>
                <p className="text-xs text-slate-500 mb-4">Active job postings grouped by career category</p>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.jobs_by_category || []}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="category" tick={{ fontSize: 10 }} interval={0} angle={-15} textAnchor="end" height={55} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="openings" fill="#0284c7" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="text-base font-bold text-slate-900 mb-1 flex items-center gap-1.5">
                  <MapPin className="w-4 h-4 text-teal-600" /> Demand by Location
                </h2>
                <p className="text-xs text-slate-500 mb-4">Regional distribution of recorded demand</p>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.by_location || []}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="location" tick={{ fontSize: 11 }} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="postings" fill="#059669" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* Row 3: Emerging Skills & Industry Breakdown */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="text-base font-bold text-slate-900 mb-1 flex items-center gap-1.5">
                  <TrendingUp className="w-4 h-4 text-teal-600" /> Emerging Skill Growth
                </h2>
                <p className="text-xs text-slate-500 mb-4">Early vs recent period growth across tracked skills</p>
                <div className="space-y-2.5">
                  {(data?.emerging_skills || []).map((em) => (
                    <div key={em.skill} className="flex items-center justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                      <div>
                        <div className="text-sm font-semibold text-slate-800">{em.skill}</div>
                        <div className="text-xs text-slate-500">
                          {em.early_postings} early vs {em.recent_postings} recent postings
                        </div>
                      </div>
                      <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                        +{em.growth_pct}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="text-base font-bold text-slate-900 mb-1">Industry-Wise Skill Demand & Experience Split</h2>
                <p className="text-xs text-slate-500 mb-4">Demand concentration across industries</p>
                <div className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.by_industry || []}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="industry" tick={{ fontSize: 10 }} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="postings" fill="#0f766e" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <div className="mt-4 pt-3 border-t border-slate-100 grid grid-cols-2 sm:grid-cols-4 gap-2">
                  {(data?.experience_distribution || []).map((eb) => (
                    <div key={eb.level} className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-center">
                      <div className="text-base font-bold text-slate-900">{eb.count}</div>
                      <div className="text-[11px] text-slate-600">{eb.level}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Row 4: K-Means Clusters */}
            <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
              <div className="flex items-center gap-2 mb-1">
                <Layers className="w-4 h-4 text-teal-600" />
                <h2 className="text-base font-bold text-slate-900">
                  K-Means Job Market Skill Clusters
                </h2>
              </div>
              <p className="text-xs text-slate-500 mb-4">
                Unsupervised clustering grouping similar job descriptions and emerging skill combinations
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {(data?.clusters || []).map((cl) => (
                  <div key={cl.cluster_id} className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="text-sm font-bold text-slate-900">{cl.cluster_label}</h3>
                      <span className="text-xs font-semibold text-teal-700 bg-teal-50 px-2 py-0.5 rounded-full border border-teal-200">
                        {cl.size_count} roles
                      </span>
                    </div>
                    <p className="mt-1.5 text-xs text-slate-600">{cl.summary_text}</p>
                    <div className="mt-3 flex flex-wrap gap-1">
                      {(cl.top_skills || []).map((sk) => (
                        <span key={sk} className="px-2 py-0.5 rounded text-[11px] bg-white border border-slate-200 text-slate-700">
                          {sk}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}
      </div>

      <Footer />
    </div>
  );
}
