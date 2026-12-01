import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BarChart3,
  Briefcase,
  CheckCircle2,
  Compass,
  FileSearch,
  Layers,
  MapPin,
  Search,
  Sparkles,
  Target,
  TrendingUp,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import JobCard from "../components/JobCard";
import api from "../services/api";

export default function HomePage() {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [location, setLocation] = useState("");
  const [experience, setExperience] = useState("");
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/public/overview/")
      .then((res) => setOverview(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    const params = new URLSearchParams();
    if (query.trim()) params.set("q", query.trim());
    if (location.trim()) params.set("location", location.trim());
    if (experience !== "") params.set("experience", experience);
    navigate(`/jobs?${params.toString()}`);
  };

  const stats = overview?.stats || {};

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      {/* Hero Section */}
      <section className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-20">
          <div className="max-w-3xl mx-auto text-center">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-700 border border-teal-200 mb-5">
              <BarChart3 className="w-3.5 h-3.5" />
              Data-Driven Job Market Intelligence & Career Navigation
            </span>
            <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-slate-900 leading-tight">
              Find the right career. Build the skills to get there.
            </h1>
            <p className="mt-4 text-base sm:text-lg text-slate-600 leading-relaxed">
              Explore opportunities, understand industry demands, and discover career paths powered by data science.
            </p>
          </div>

          {/* Search Bar inspired by Indeed */}
          <form
            onSubmit={handleSearch}
            className="mt-9 max-w-5xl mx-auto bg-white rounded-2xl border border-slate-300 shadow-sm p-2.5 grid grid-cols-1 md:grid-cols-12 gap-2"
          >
            <div className="md:col-span-5 flex items-center gap-2.5 px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 focus-within:border-teal-500 focus-within:bg-white">
              <Search className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Job title, keyword, or skill (e.g. Python, Data Analyst)"
                className="w-full bg-transparent text-sm text-slate-900 placeholder-slate-400 focus:outline-none"
              />
            </div>

            <div className="md:col-span-3 flex items-center gap-2.5 px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 focus-within:border-teal-500 focus-within:bg-white">
              <MapPin className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type="text"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="Location (e.g. Bengaluru, Remote)"
                className="w-full bg-transparent text-sm text-slate-900 placeholder-slate-400 focus:outline-none"
              />
            </div>

            <div className="md:col-span-2 flex items-center px-3 py-2 rounded-xl bg-slate-50 border border-slate-200">
              <select
                value={experience}
                onChange={(e) => setExperience(e.target.value)}
                aria-label="Experience level"
                className="w-full bg-transparent text-sm text-slate-700 focus:outline-none"
              >
                <option value="">Any experience</option>
                <option value="1">0-1 years</option>
                <option value="3">Up to 3 years</option>
                <option value="5">Up to 5 years</option>
                <option value="10">5+ years</option>
              </select>
            </div>

            <div className="md:col-span-2">
              <button
                type="submit"
                className="w-full h-full min-h-[42px] px-4 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold transition-colors shadow-sm"
              >
                Search Jobs
              </button>
            </div>
          </form>

          {/* Trending Job Searches */}
          <div className="mt-6 max-w-4xl mx-auto flex flex-wrap items-center justify-center gap-2 text-xs">
            <span className="font-semibold text-slate-500">Trending searches:</span>
            {(overview?.trending_searches || ["Data Analyst", "Python Developer", "Machine Learning", "React Frontend", "Cloud Engineer"]).map(
              (term) => (
                <button
                  key={term}
                  onClick={() => navigate(`/jobs?q=${encodeURIComponent(term)}`)}
                  className="px-3 py-1 rounded-full bg-slate-100 hover:bg-teal-50 text-slate-700 hover:text-teal-700 border border-slate-200 transition-colors"
                >
                  {term}
                </button>
              )
            )}
          </div>
        </div>
      </section>

      {/* Platform Statistics */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-6 w-full">
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
          {[
            { label: "Active Jobs", value: stats.active_jobs ?? "--", icon: Briefcase },
            { label: "Career Roles", value: stats.job_roles ?? "--", icon: Compass },
            { label: "Standardized Skills", value: stats.standardized_skills ?? "--", icon: Award },
            { label: "Verified Employers", value: stats.verified_employers ?? "--", icon: CheckCircle2 },
            { label: "Institutions", value: stats.partner_institutions ?? "--", icon: Layers },
            { label: "Resumes Analyzed", value: stats.resumes_analyzed ?? "--", icon: FileSearch },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.label}
                className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm flex items-center gap-3"
              >
                <div className="w-9 h-9 rounded-lg bg-teal-50 text-teal-700 flex items-center justify-center shrink-0">
                  <Icon className="w-4 h-4" />
                </div>
                <div>
                  <div className="text-lg font-bold text-slate-900">{item.value}</div>
                  <div className="text-xs text-slate-500">{item.label}</div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Popular Categories & Trending Skills */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-12 w-full">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold text-slate-900">Popular Career Categories</h2>
              <Link to="/careers" className="text-xs font-semibold text-teal-700 hover:underline inline-flex items-center gap-1">
                Explore all roles <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {(overview?.popular_categories || []).map((cat) => (
                <button
                  key={cat.category}
                  onClick={() => navigate(`/jobs?category=${encodeURIComponent(cat.category)}`)}
                  className="flex items-center justify-between p-3.5 rounded-lg border border-slate-200 hover:border-teal-300 hover:bg-teal-50/40 text-left transition-colors"
                >
                  <span className="text-sm font-semibold text-slate-800">{cat.category}</span>
                  <span className="text-xs font-medium text-teal-700 bg-teal-50 px-2.5 py-0.5 rounded-full">
                    {cat.count} openings
                  </span>
                </button>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold text-slate-900">Trending Skills</h2>
              <Link to="/skill-trends" className="text-xs font-semibold text-teal-700 hover:underline">
                View trends
              </Link>
            </div>
            <div className="flex flex-wrap gap-2">
              {(overview?.trending_skills || []).map((skill) => (
                <button
                  key={skill}
                  onClick={() => navigate(`/jobs?skill=${encodeURIComponent(skill)}`)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-50 hover:bg-teal-50 text-slate-700 hover:text-teal-700 border border-slate-200 transition-colors"
                >
                  <TrendingUp className="w-3.5 h-3.5 text-teal-600" />
                  {skill}
                </button>
              ))}
            </div>
            <div className="mt-5 pt-4 border-t border-slate-100">
              <div className="text-xs font-semibold text-slate-700">Career Insights Snapshot</div>
              <p className="mt-1 text-xs text-slate-500 leading-relaxed">
                Explore demand shifts across industries, regional salary benchmarks, and K-Means job market skill clusters.
              </p>
              <Link
                to="/insights"
                className="mt-3 inline-flex items-center gap-1.5 text-xs font-semibold text-teal-700 hover:text-teal-800"
              >
                Open Market Intelligence <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Recently Added Jobs */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-12 w-full">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h2 className="text-xl font-bold text-slate-900">Recently Added Jobs</h2>
            <p className="text-sm text-slate-500">Live postings from verified demonstration employers</p>
          </div>
          <Link
            to="/jobs"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-semibold border border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
          >
            Browse All Jobs <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        {loading ? (
          <div className="text-sm text-slate-500 py-8">Loading recent opportunities...</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {(overview?.recent_jobs || []).map((job) => (
              <JobCard
                key={job.id}
                job={job}
                onViewDetails={(j) => navigate(`/jobs?jobId=${j.id}`)}
              />
            ))}
          </div>
        )}
      </section>

      {/* Resume Analysis & Career Recommendation Showcase */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-14 w-full">
        <div className="bg-white rounded-2xl border border-slate-200 p-8 sm:p-10 shadow-sm grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
          <div>
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-700 border border-teal-200">
              <Sparkles className="w-3.5 h-3.5" />
              Explainable ML Career Engine
            </span>
            <h2 className="mt-4 text-2xl sm:text-3xl font-bold text-slate-900">
              Upload your resume. Unlock personalized skill-gap intelligence.
            </h2>
            <p className="mt-3 text-sm sm:text-base text-slate-600 leading-relaxed">
              Our NLP parser extracts technical and soft skills from PDF or DOCX resumes, classifies suitable career tracks, and computes transparent compatibility scores against real job requirements.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <Link
                to="/register"
                className="px-5 py-2.5 rounded-xl text-sm font-semibold bg-teal-600 text-white hover:bg-teal-700 transition-colors"
              >
                Analyze My Resume
              </Link>
              <Link
                to="/insights"
                className="px-5 py-2.5 rounded-xl text-sm font-semibold border border-slate-300 text-slate-700 hover:bg-slate-50 transition-colors"
              >
                View Market Benchmarks
              </Link>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[
              {
                icon: FileSearch,
                title: "PDF & DOCX Parsing",
                desc: "Automatic extraction of skills, education, certifications, projects, and experience.",
              },
              {
                icon: Target,
                title: "Explainable Scoring",
                desc: "Weighted match breakdown across required skills, preferred skills, TF-IDF similarity, and experience.",
              },
              {
                icon: Compass,
                title: "Skill Gap Reports",
                desc: "Compare your current profile against any target role to pinpoint high-impact missing skills.",
              },
              {
                icon: TrendingUp,
                title: "Learning Roadmaps",
                desc: "Sequenced courses, project ideas, and progress tracking tied to career readiness.",
              },
            ].map((feat) => {
              const Icon = feat.icon;
              return (
                <div key={feat.title} className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                  <Icon className="w-5 h-5 text-teal-600 mb-2" />
                  <h3 className="text-sm font-semibold text-slate-900">{feat.title}</h3>
                  <p className="mt-1 text-xs text-slate-600 leading-relaxed">{feat.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
