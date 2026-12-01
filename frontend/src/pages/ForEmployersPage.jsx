import React from "react";
import { Link } from "react-router-dom";
import { BarChart3, Building2, CheckCircle2, Search, ShieldCheck, Users } from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

export default function ForEmployersPage() {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      <section className="bg-white border-b border-slate-200 py-14">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-700 border border-teal-200">
            <Building2 className="w-3.5 h-3.5" />
            CareerScope for Employers & Recruiters
          </span>
          <h1 className="mt-4 text-3xl sm:text-4xl font-bold text-slate-900">
            Hire skill-verified talent with explainable compatibility matching
          </h1>
          <p className="mt-3 text-base text-slate-600 max-w-2xl mx-auto">
            Publish structured job descriptions, define required and preferred skill taxonomies, and manage applicant pipelines securely.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <Link
              to="/register?role=recruiter"
              className="px-5 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold"
            >
              Create Employer Account
            </Link>
            <Link
              to="/login"
              className="px-5 py-2.5 rounded-xl border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 text-sm font-semibold"
            >
              Recruiter Sign In
            </Link>
          </div>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12 flex-1 w-full">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[
            {
              icon: CheckCircle2,
              title: "Structured Skill Matching",
              desc: "Define weighted required and preferred skills so candidates see exact alignment before applying.",
            },
            {
              icon: Users,
              title: "Applicant Pipeline & Shortlisting",
              desc: "Review applications, inspect consented candidate summaries, and update statuses with instant notifications.",
            },
            {
              icon: ShieldCheck,
              title: "Consent-First Candidate Search",
              desc: "Search candidates who explicitly opt into recruiter discovery, with full employer-level data isolation.",
            },
            {
              icon: BarChart3,
              title: "Recruitment Analytics",
              desc: "Monitor job performance, applications per posting, shortlisting ratios, and applicant skill distributions.",
            },
            {
              icon: Search,
              title: "Market Salary & Skill Benchmarks",
              desc: "Align your compensation and skill requirements against real-time market demand datasets.",
            },
            {
              icon: Building2,
              title: "Verified Employer Trust",
              desc: "Platform Admin verification badges help candidates identify trusted employers.",
            },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.title} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                <Icon className="w-6 h-6 text-teal-600 mb-3" />
                <h3 className="text-base font-bold text-slate-900">{item.title}</h3>
                <p className="mt-1.5 text-sm text-slate-600 leading-relaxed">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      <Footer />
    </div>
  );
}
