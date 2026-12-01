import React, { useEffect, useState } from "react";
import { Award, Cpu, Database, Layers, Play, Upload } from "lucide-react";
import DashboardLayout from "../../layouts/DashboardLayout";
import { StatCard } from "../candidate/CandidateOverview";
import api from "../../services/api";

export function MarketAnalystOverview() {
  const [mkt, setMkt] = useState(null);
  const [datasets, setDatasets] = useState([]);

  useEffect(() => {
    api.get("/public/market-intelligence/").then((res) => setMkt(res.data)).catch(() => {});
    api.get("/market/datasets/").then((res) => setDatasets(res.data || [])).catch(() => {});
  }, []);

  return (
    <DashboardLayout title="Market Intelligence Analyst" subtitle="Manage demand datasets, skill clustering, and industry trend analytics">
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Stored Datasets" value={datasets.length} icon={Database} />
          <StatCard label="Demand Records" value={mkt?.dataset_meta?.record_count ?? 0} icon={Layers} />
          <StatCard label="Skill Clusters" value={mkt?.clusters?.length ?? 0} icon={Cpu} />
          <StatCard label="Tracked Industries" value={mkt?.filters?.industries?.length ?? 0} icon={Award} />
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-sm font-bold text-slate-900 mb-3">Active K-Means Market Clusters</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(mkt?.clusters || []).map((cl) => (
              <div key={cl.cluster_id} className="p-4 rounded-lg bg-slate-50 border border-slate-200">
                <div className="font-bold text-sm text-slate-900">{cl.cluster_label} ({cl.size_count} roles)</div>
                <p className="text-xs text-slate-600 mt-1">{cl.summary_text}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export function DatasetManagementPage() {
  const [datasets, setDatasets] = useState([]);
  const [file, setFile] = useState(null);
  const [name, setName] = useState("");
  const [period, setPeriod] = useState("2026 Q4");
  const [nClusters, setNClusters] = useState(5);
  const [msg, setMsg] = useState("");

  const load = () => api.get("/market/datasets/").then((res) => setDatasets(res.data || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const handleImport = async (e) => {
    e.preventDefault();
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    fd.append("name", name || "Uploaded Demand CSV");
    fd.append("period_label", period);
    const res = await api.post("/market/datasets/", fd, { headers: { "Content-Type": "multipart/form-data" } });
    setMsg(`Imported ${res.data.record_count} demand records.`);
    setFile(null);
    setName("");
    load();
  };

  const handleCluster = async () => {
    const res = await api.post("/market/datasets/", { action: "run_clustering", n_clusters: Number(nClusters) });
    setMsg(`Executed K-Means clustering: generated ${res.data.clusters?.length || 0} interpretable clusters.`);
  };

  const handleClean = async (id) => {
    await api.post("/market/datasets/", { action: "clean_dataset", dataset_id: id });
    setMsg("Dataset cleaned and validated.");
    load();
  };

  return (
    <DashboardLayout title="Dataset & Clustering Management" subtitle="Import CSV datasets, preprocess demand records, and execute K-Means clustering">
      <div className="space-y-6">
        {msg && <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800">{msg}</div>}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form onSubmit={handleImport} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <Upload className="w-4 h-4 text-teal-600" /> Import Demand CSV Dataset
            </h2>
            <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Dataset Name" className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input value={period} onChange={(e) => setPeriod(e.target.value)} placeholder="Period Label (e.g. Oct 2026)" className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files?.[0] || null)} className="text-xs" required />
            <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold">
              Import & Preprocess CSV
            </button>
          </form>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <Layers className="w-4 h-4 text-teal-600" /> Run K-Means Job & Skill Clustering
            </h2>
            <p className="text-xs text-slate-500">
              Groups stored job descriptions and skill profiles into human-readable market tracks.
            </p>
            <div className="flex items-center gap-3">
              <input type="number" min={2} max={8} value={nClusters} onChange={(e) => setNClusters(e.target.value)} className="w-24 px-3 py-2 rounded-lg border border-slate-300 text-sm" />
              <button onClick={handleCluster} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-slate-800 text-white text-xs font-semibold">
                <Play className="w-3.5 h-3.5" /> Execute K-Means Clustering
              </button>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Dataset Name</th>
                <th className="px-4 py-3">Period</th>
                <th className="px-4 py-3">Records</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {datasets.map((d) => (
                <tr key={d.id}>
                  <td className="px-4 py-3 font-medium text-slate-900">{d.name}</td>
                  <td className="px-4 py-3 text-xs text-slate-600">{d.period_label}</td>
                  <td className="px-4 py-3 font-semibold text-teal-700">{d.record_count}</td>
                  <td className="px-4 py-3 text-xs capitalize">{d.status}</td>
                  <td className="px-4 py-3">
                    <button onClick={() => handleClean(d.id)} className="text-xs font-semibold text-teal-700 hover:underline">
                      Clean & Validate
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

export function SkillTaxonomyManagePage() {
  const [data, setData] = useState({ categories: [], skills: [] });
  const [name, setName] = useState("");
  const [catId, setCatId] = useState("");
  const [demand, setDemand] = useState(75);

  const load = () => api.get("/public/skills/").then((res) => {
    setData(res.data);
    if (!catId && res.data.categories?.length) setCatId(String(res.data.categories[0].id));
  }).catch(() => {});
  useEffect(() => { load(); }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    await api.post("/admin/skills/", { name, category_id: Number(catId), market_demand_score: Number(demand) });
    setName("");
    load();
  };

  return (
    <DashboardLayout title="Skill Taxonomy Management" subtitle="Standardize skills and categories used across NLP parsing and recommendations">
      <div className="space-y-6">
        <form onSubmit={handleAdd} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm grid grid-cols-1 sm:grid-cols-4 gap-3">
          <input required value={name} onChange={(e) => setName(e.target.value)} placeholder="New Skill Name" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <select value={catId} onChange={(e) => setCatId(e.target.value)} className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white">
            {data.categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <input type="number" min={1} max={100} value={demand} onChange={(e) => setDemand(e.target.value)} placeholder="Demand Score" className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">Add Skill</button>
        </form>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <div className="text-xs font-semibold text-slate-500 mb-3">Total Active Skills: {data.skills.length}</div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
            {data.skills.slice(0, 60).map((s) => (
              <div key={s.id} className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between text-xs">
                <div>
                  <div className="font-semibold text-slate-900">{s.name}</div>
                  <div className="text-slate-500">{s.category_name}</div>
                </div>
                <span className="font-bold text-teal-700">{s.market_demand_score}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
