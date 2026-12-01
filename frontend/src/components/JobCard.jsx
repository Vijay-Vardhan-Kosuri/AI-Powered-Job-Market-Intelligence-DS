import React from "react";
import { Bookmark, Building2, CheckCircle2, Clock, MapPin } from "lucide-react";

export function formatSalary(min, max) {
  if (!min && !max) return "Salary not disclosed";
  const fmt = (n) => `INR ${(n / 100000).toFixed(1)}L`;
  if (min && max) return `${fmt(min)} - ${fmt(max)} / yr`;
  return `${fmt(min || max)} / yr`;
}

export default function JobCard({
  job,
  onViewDetails,
  onSave,
  onApply,
  showActions = true,
}) {
  const companyInitials = (job.company_name || "CS")
    .split(" ")
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm hover:border-teal-300 transition-colors flex flex-col justify-between">
      <div>
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 rounded-lg bg-slate-100 border border-slate-200 text-slate-700 font-bold text-xs flex items-center justify-center shrink-0">
              {companyInitials}
            </div>
            <div>
              <h3
                onClick={() => onViewDetails?.(job)}
                className="text-base font-semibold text-slate-900 hover:text-teal-700 cursor-pointer"
              >
                {job.title}
              </h3>
              <div className="flex items-center gap-1.5 text-sm text-slate-600 mt-0.5">
                <Building2 className="w-3.5 h-3.5 text-slate-400" />
                <span>{job.company_name}</span>
                {job.company_verified && (
                  <CheckCircle2 className="w-3.5 h-3.5 text-teal-600" title="Verified Employer" />
                )}
              </div>
            </div>
          </div>

          {typeof job.compatibility_score === "number" && (
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-700 border border-teal-200 shrink-0">
              {job.compatibility_score}% Match
            </span>
          )}
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1.5 text-xs text-slate-600">
          <span className="inline-flex items-center gap-1">
            <MapPin className="w-3.5 h-3.5 text-slate-400" />
            {job.location} ({job.work_mode})
          </span>
          <span className="inline-flex items-center gap-1">
            <Clock className="w-3.5 h-3.5 text-slate-400" />
            {job.experience_min}-{job.experience_max} yrs
          </span>
          <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-medium capitalize">
            {(job.employment_type || "").replace("_", " ")}
          </span>
        </div>

        <div className="mt-2.5 text-sm font-medium text-slate-800">
          {formatSalary(job.salary_min, job.salary_max)}
        </div>

        {job.required_skills?.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {job.required_skills.slice(0, 5).map((sk) => (
              <span
                key={sk}
                className="px-2 py-0.5 rounded-md text-xs bg-slate-50 text-slate-700 border border-slate-200"
              >
                {sk}
              </span>
            ))}
          </div>
        )}
      </div>

      {showActions && (
        <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
          <button
            onClick={() => onViewDetails?.(job)}
            className="text-xs font-semibold text-teal-700 hover:text-teal-800"
          >
            View Details
          </button>
          <div className="flex items-center gap-2">
            {onSave && (
              <button
                onClick={() => onSave(job)}
                className={`inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                  job.is_saved
                    ? "bg-teal-50 text-teal-700 border-teal-200"
                    : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50"
                }`}
              >
                <Bookmark className="w-3.5 h-3.5" />
                {job.is_saved ? "Saved" : "Save"}
              </button>
            )}
            {onApply && (
              <button
                onClick={() => onApply(job)}
                disabled={job.is_applied}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
                  job.is_applied
                    ? "bg-slate-100 text-slate-500 cursor-not-allowed"
                    : "bg-teal-600 text-white hover:bg-teal-700"
                }`}
              >
                {job.is_applied ? "Applied" : "Apply Now"}
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
