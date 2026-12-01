import React from "react";
import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="bg-white border-t border-slate-200 mt-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div>
            <div className="text-lg font-bold text-slate-900">
              Career<span className="text-teal-600">Scope</span>
            </div>
            <p className="mt-2 text-sm text-slate-600 leading-relaxed">
              Job market intelligence, explainable career recommendations, and skill-gap roadmaps powered by data science.
            </p>
          </div>
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
              Job Seekers
            </h4>
            <ul className="space-y-2 text-sm text-slate-600">
              <li><Link to="/jobs" className="hover:text-teal-700">Find Jobs</Link></li>
              <li><Link to="/careers" className="hover:text-teal-700">Explore Careers</Link></li>
              <li><Link to="/skill-trends" className="hover:text-teal-700">Skill Trends</Link></li>
              <li><Link to="/register" className="hover:text-teal-700">Upload Resume</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
              Organizations
            </h4>
            <ul className="space-y-2 text-sm text-slate-600">
              <li><Link to="/employers" className="hover:text-teal-700">For Employers</Link></li>
              <li><Link to="/insights" className="hover:text-teal-700">Career Insights</Link></li>
              <li><Link to="/login" className="hover:text-teal-700">Institution Portal</Link></li>
              <li><Link to="/login" className="hover:text-teal-700">Counselor Workspace</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
              Data Transparency
            </h4>
            <p className="text-xs text-slate-500 leading-relaxed">
              Compatibility scores represent criteria alignment and are not guarantees of employment. Sample datasets and demo postings are clearly labeled for evaluation.
            </p>
          </div>
        </div>
        <div className="mt-8 pt-6 border-t border-slate-100 flex flex-col sm:flex-row justify-between items-center text-xs text-slate-500 gap-2">
          <span>CareerScope Platform. Built with Django, MySQL, scikit-learn, and React.</span>
          <span>Role-Based Access Control & Consent-First Privacy</span>
        </div>
      </div>
    </footer>
  );
}
