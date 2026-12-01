import React, { useEffect, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import {
  Bookmark,
  Briefcase,
  Building2,
  CheckCircle2,
  Flag,
  MapPin,
  Search,
  SlidersHorizontal,
  X,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import JobCard, { formatSalary } from "../components/JobCard";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

export default function FindJobsPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [filters, setFilters] = useState({
    q: searchParams.get("q") || "",
    location: searchParams.get("location") || "",
    skill: searchParams.get("skill") || "",
    company: "",
    category: searchParams.get("category") || "",
    work_mode: "",
    employment_type: "",
    experience: searchParams.get("experience") || "",
    min_salary: "",
    sort: "date",
  });

  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedJob, setSelectedJob] = useState(null);
  const [coverNote, setCoverNote] = useState("");
  const [feedback, setFeedback] = useState("");

  const fetchJobs = async (activeFilters = filters) => {
    setLoading(true);
    try {
      const params = {};
      Object.entries(activeFilters).forEach(([k, v]) => {
        if (v !== "" && v !== null) params[k] = v;
      });
      const res = await api.get("/public/jobs/", { params });
      const list = res.data.results || [];
      setJobs(list);

      const jobIdParam = searchParams.get("jobId");
      if (jobIdParam && !selectedJob) {
        const match = list.find((j) => String(j.id) === String(jobIdParam));
        if (match) setSelectedJob(match);
      }
    } catch {
      setJobs([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchJobs();
  }, []);

  const handleSave = async (job) => {
    if (!user) {
      navigate("/login");
      return;
    }
    try {
      const res = await api.post(`/saved-jobs/${job.id}/`);
      setJobs((prev) =>
        prev.map((j) => (j.id === job.id ? { ...j, is_saved: res.data.saved } : j))
      );
      if (selectedJob?.id === job.id) {
        setSelectedJob((prev) => ({ ...prev, is_saved: res.data.saved }));
      }
    } catch (err) {
      setFeedback(err.response?.data?.message || "Unable to save job.");
    }
  };

  const handleApply = async (job) => {
    if (!user) {
      navigate("/login");
      return;
    }
    try {
      await api.post(`/jobs/${job.id}/apply/`, { cover_note: coverNote });
      setJobs((prev) =>
        prev.map((j) => (j.id === job.id ? { ...j, is_applied: true } : j))
      );
      if (selectedJob?.id === job.id) {
        setSelectedJob((prev) => ({ ...prev, is_applied: true }));
      }
      setCoverNote("");
      setFeedback(`Application submitted for ${job.title}.`);
    } catch (err) {
      setFeedback(err.response?.data?.message || "Could not submit application.");
    }
  };

  const handleReport = async (job) => {
    if (!user) {
      navigate("/login");
      return;
    }
    try {
      await api.post(`/jobs/${job.id}/report/`, {
        reason: "Needs moderation review",
        details: "Flagged via public job board.",
      });
      setFeedback("Job posting flagged for Platform Admin review.");
    } catch {
      setFeedback("Unable to submit report.");
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      <div className="bg-white border-b border-slate-200 py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-2xl font-bold text-slate-900">Find Jobs</h1>
          <p className="text-sm text-slate-500 mt-1">
            Search verified openings with real-time skill compatibility scoring
          </p>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              fetchJobs();
            }}
            className="mt-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-2.5"
          >
            <div className="lg:col-span-2 flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-300 bg-white">
              <Search className="w-4 h-4 text-slate-400" />
              <input
                type="text"
                value={filters.q}
                onChange={(e) => setFilters({ ...filters, q: e.target.value })}
                placeholder="Job title or keyword"
                className="w-full text-sm focus:outline-none"
              />
            </div>
            <div className="flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-300 bg-white">
              <MapPin className="w-4 h-4 text-slate-400" />
              <input
                type="text"
                value={filters.location}
                onChange={(e) => setFilters({ ...filters, location: e.target.value })}
                placeholder="Location"
                className="w-full text-sm focus:outline-none"
              />
            </div>
            <input
              type="text"
              value={filters.skill}
              onChange={(e) => setFilters({ ...filters, skill: e.target.value })}
              placeholder="Skill (e.g. Python)"
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white focus:outline-none"
            />
            <select
              value={filters.work_mode}
              onChange={(e) => setFilters({ ...filters, work_mode: e.target.value })}
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white focus:outline-none"
            >
              <option value="">All work modes</option>
              <option value="remote">Remote</option>
              <option value="hybrid">Hybrid</option>
              <option value="onsite">On-site</option>
            </select>
            <button
              type="submit"
              className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold"
            >
              Apply Filters
            </button>
          </form>

          <div className="mt-3 flex flex-wrap items-center gap-3 text-xs">
            <span className="inline-flex items-center gap-1 font-medium text-slate-500">
              <SlidersHorizontal className="w-3.5 h-3.5" /> Refine:
            </span>
            <select
              value={filters.employment_type}
              onChange={(e) => {
                const next = { ...filters, employment_type: e.target.value };
                setFilters(next);
                fetchJobs(next);
              }}
              className="px-2.5 py-1.5 rounded-lg border border-slate-200 bg-slate-50 text-slate-700"
            >
              <option value="">Any employment type</option>
              <option value="full_time">Full-time</option>
              <option value="internship">Internship</option>
              <option value="contract">Contract</option>
            </select>

            <select
              value={filters.experience}
              onChange={(e) => {
                const next = { ...filters, experience: e.target.value };
                setFilters(next);
                fetchJobs(next);
              }}
              className="px-2.5 py-1.5 rounded-lg border border-slate-200 bg-slate-50 text-slate-700"
            >
              <option value="">Any experience</option>
              <option value="1">Fresher / 0-1 yr</option>
              <option value="3">Up to 3 yrs</option>
              <option value="5">Up to 5 yrs</option>
            </select>

            <input
              type="number"
              value={filters.min_salary}
              onChange={(e) => setFilters({ ...filters, min_salary: e.target.value })}
              placeholder="Min salary (INR)"
              className="w-36 px-2.5 py-1.5 rounded-lg border border-slate-200 bg-slate-50 text-slate-700"
            />

            <select
              value={filters.sort}
              onChange={(e) => {
                const next = { ...filters, sort: e.target.value };
                setFilters(next);
                fetchJobs(next);
              }}
              className="px-2.5 py-1.5 rounded-lg border border-slate-200 bg-slate-50 text-slate-700"
            >
              <option value="date">Sort: Most Recent</option>
              <option value="relevance">Sort: Compatibility Score</option>
            </select>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 flex-1 w-full">
        {feedback && (
          <div className="mb-4 px-4 py-3 rounded-lg bg-teal-50 border border-teal-200 text-sm text-teal-800 flex items-center justify-between">
            <span>{feedback}</span>
            <button onClick={() => setFeedback("")}><X className="w-4 h-4" /></button>
          </div>
        )}

        <div className="text-xs font-semibold text-slate-500 mb-4">
          Showing {jobs.length} matching opportunities
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className={`${selectedJob ? "lg:col-span-7" : "lg:col-span-12"} grid grid-cols-1 ${selectedJob ? "md:grid-cols-1" : "md:grid-cols-2 lg:grid-cols-3"} gap-4`}>
            {loading ? (
              <div className="text-sm text-slate-500">Searching opportunities...</div>
            ) : jobs.length === 0 ? (
              <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
                No jobs matched your current filters. Try clearing location or skill filters.
              </div>
            ) : (
              jobs.map((job) => (
                <JobCard
                  key={job.id}
                  job={job}
                  onViewDetails={setSelectedJob}
                  onSave={user?.primary_role_code === "candidate" || !user ? handleSave : null}
                  onApply={user?.primary_role_code === "candidate" || !user ? handleApply : null}
                />
              ))
            )}
          </div>

          {selectedJob && (
            <div className="lg:col-span-5">
              <div className="sticky top-20 bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h2 className="text-xl font-bold text-slate-900">{selectedJob.title}</h2>
                    <div className="flex items-center gap-1.5 text-sm text-slate-600 mt-1">
                      <Building2 className="w-4 h-4 text-slate-400" />
                      <span>{selectedJob.company_name}</span>
                      {selectedJob.company_verified && <CheckCircle2 className="w-4 h-4 text-teal-600" />}
                    </div>
                  </div>
                  <button
                    onClick={() => setSelectedJob(null)}
                    className="p-1.5 rounded-lg text-slate-400 hover:bg-slate-100"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>

                <div className="mt-4 grid grid-cols-2 gap-2 text-xs text-slate-600 bg-slate-50 p-3 rounded-lg border border-slate-200">
                  <div><strong>Location:</strong> {selectedJob.location} ({selectedJob.work_mode})</div>
                  <div><strong>Experience:</strong> {selectedJob.experience_min}-{selectedJob.experience_max} yrs</div>
                  <div><strong>Education:</strong> {selectedJob.education_requirement}</div>
                  <div><strong>Compensation:</strong> {formatSalary(selectedJob.salary_min, selectedJob.salary_max)}</div>
                </div>

                {selectedJob.compatibility_breakdown && (
                  <div className="mt-4 p-4 rounded-xl bg-teal-50/60 border border-teal-200">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold uppercase text-teal-800">
                        Compatibility Alignment
                      </span>
                      <span className="text-lg font-bold text-teal-700">
                        {selectedJob.compatibility_score}%
                      </span>
                    </div>
                    <div className="mt-2 grid grid-cols-2 gap-1.5 text-xs text-slate-700">
                      <div>Required Skills: {selectedJob.compatibility_breakdown.required_skill_score}%</div>
                      <div>Preferred Skills: {selectedJob.compatibility_breakdown.preferred_skill_score}%</div>
                      <div>Text Similarity: {selectedJob.compatibility_breakdown.text_similarity_score}%</div>
                      <div>Experience Fit: {selectedJob.compatibility_breakdown.experience_score}%</div>
                    </div>
                    {selectedJob.compatibility_breakdown.missing_required_skills?.length > 0 && (
                      <div className="mt-2 text-xs text-amber-800">
                        <strong>Missing required skills:</strong>{" "}
                        {selectedJob.compatibility_breakdown.missing_required_skills.join(", ")}
                      </div>
                    )}
                    <p className="mt-2 text-[11px] text-slate-500">
                      {selectedJob.compatibility_breakdown.explanation?.disclaimer}
                    </p>
                  </div>
                )}

                <div className="mt-4">
                  <h3 className="text-sm font-semibold text-slate-900">Role Description</h3>
                  <p className="mt-1.5 text-sm text-slate-600 leading-relaxed whitespace-pre-line">
                    {selectedJob.description}
                  </p>
                </div>

                <div className="mt-4">
                  <h3 className="text-sm font-semibold text-slate-900">Required Skills</h3>
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {selectedJob.required_skills?.map((s) => (
                      <span key={s} className="px-2.5 py-1 rounded-md text-xs font-medium bg-teal-50 text-teal-800 border border-teal-200">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                {selectedJob.preferred_skills?.length > 0 && (
                  <div className="mt-4">
                    <h3 className="text-sm font-semibold text-slate-900">Preferred Skills</h3>
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {selectedJob.preferred_skills.map((s) => (
                        <span key={s} className="px-2.5 py-1 rounded-md text-xs bg-slate-100 text-slate-700 border border-slate-200">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                <div className="mt-5 pt-4 border-t border-slate-200 space-y-3">
                  <textarea
                    rows={2}
                    value={coverNote}
                    onChange={(e) => setCoverNote(e.target.value)}
                    placeholder="Optional cover note for recruiter..."
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs focus:outline-none focus:border-teal-500"
                  />
                  <div className="flex items-center justify-between gap-2">
                    <button
                      onClick={() => handleApply(selectedJob)}
                      disabled={selectedJob.is_applied}
                      className={`flex-1 py-2.5 rounded-lg text-sm font-semibold ${
                        selectedJob.is_applied
                          ? "bg-slate-100 text-slate-500 cursor-not-allowed"
                          : "bg-teal-600 hover:bg-teal-700 text-white"
                      }`}
                    >
                      {selectedJob.is_applied ? "Already Applied" : "Apply Now"}
                    </button>
                    <button
                      onClick={() => handleSave(selectedJob)}
                      className="px-3.5 py-2.5 rounded-lg border border-slate-300 text-slate-700 hover:bg-slate-50 text-sm font-medium inline-flex items-center gap-1"
                    >
                      <Bookmark className="w-4 h-4" />
                      {selectedJob.is_saved ? "Saved" : "Save"}
                    </button>
                    <button
                      onClick={() => handleReport(selectedJob)}
                      title="Report job"
                      className="p-2.5 rounded-lg border border-slate-200 text-slate-500 hover:text-rose-600 hover:bg-rose-50"
                    >
                      <Flag className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      <Footer />
    </div>
  );
}
