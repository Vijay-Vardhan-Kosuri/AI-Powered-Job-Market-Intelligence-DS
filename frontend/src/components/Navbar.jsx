import React, { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { Briefcase, LogOut, Menu, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout, getDashboardPath } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  const navLinkClass = ({ isActive }) =>
    `text-sm font-medium transition-colors px-2 py-1.5 rounded-md ${
      isActive
        ? "text-teal-700 bg-teal-50"
        : "text-slate-700 hover:text-teal-700 hover:bg-slate-50"
    }`;

  return (
    <header className="sticky top-0 z-40 bg-white border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div className="flex items-center gap-8">
          <Link to="/" className="flex items-center gap-2">
            <span className="inline-flex items-center justify-center w-8 h-8 rounded-lg bg-teal-600 text-white">
              <Briefcase className="w-4 h-4" />
            </span>
            <span className="text-xl font-bold tracking-tight text-slate-900">
              Career<span className="text-teal-600">Scope</span>
            </span>
          </Link>

          <nav className="hidden md:flex items-center gap-2">
            <NavLink to="/jobs" className={navLinkClass}>
              Find Jobs
            </NavLink>
            <NavLink to="/careers" className={navLinkClass}>
              Explore Careers
            </NavLink>
            <NavLink to="/insights" className={navLinkClass}>
              Career Insights
            </NavLink>
            <NavLink to="/skill-trends" className={navLinkClass}>
              Skill Trends
            </NavLink>
            <NavLink to="/employers" className={navLinkClass}>
              For Employers
            </NavLink>
          </nav>
        </div>

        <div className="hidden md:flex items-center gap-3">
          {user ? (
            <>
              <Link
                to={getDashboardPath()}
                className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg text-sm font-semibold text-teal-700 bg-teal-50 hover:bg-teal-100 border border-teal-200 transition-colors"
              >
                <span className="w-6 h-6 rounded-full bg-teal-600 text-white text-xs font-bold flex items-center justify-center">
                  {user.initials || "CS"}
                </span>
                <span>Dashboard</span>
              </Link>
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium text-slate-600 hover:text-slate-900 hover:bg-slate-100"
              >
                <LogOut className="w-4 h-4" />
                <span>Sign Out</span>
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="px-4 py-2 rounded-lg text-sm font-semibold text-slate-700 hover:text-teal-700 hover:bg-slate-50 transition-colors"
              >
                Sign In
              </Link>
              <Link
                to="/register"
                className="px-4 py-2 rounded-lg text-sm font-semibold bg-teal-600 text-white hover:bg-teal-700 transition-colors shadow-sm"
              >
                Get Started
              </Link>
            </>
          )}
        </div>

        <button
          className="md:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
          onClick={() => setMobileOpen(!mobileOpen)}
          aria-label="Toggle navigation menu"
        >
          {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {mobileOpen && (
        <div className="md:hidden border-t border-slate-200 bg-white px-4 py-3 space-y-2">
          <div className="flex flex-col space-y-1">
            <Link to="/jobs" onClick={() => setMobileOpen(false)} className="px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50">
              Find Jobs
            </Link>
            <Link to="/careers" onClick={() => setMobileOpen(false)} className="px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50">
              Explore Careers
            </Link>
            <Link to="/insights" onClick={() => setMobileOpen(false)} className="px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50">
              Career Insights
            </Link>
            <Link to="/skill-trends" onClick={() => setMobileOpen(false)} className="px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50">
              Skill Trends
            </Link>
            <Link to="/employers" onClick={() => setMobileOpen(false)} className="px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50">
              For Employers
            </Link>
          </div>
          <div className="pt-2 border-t border-slate-100 flex items-center gap-2">
            {user ? (
              <Link
                to={getDashboardPath()}
                onClick={() => setMobileOpen(false)}
                className="w-full text-center px-4 py-2 rounded-lg text-sm font-semibold bg-teal-600 text-white"
              >
                Open Dashboard
              </Link>
            ) : (
              <>
                <Link to="/login" onClick={() => setMobileOpen(false)} className="flex-1 text-center px-4 py-2 rounded-lg text-sm font-semibold border border-slate-300 text-slate-700">
                  Sign In
                </Link>
                <Link to="/register" onClick={() => setMobileOpen(false)} className="flex-1 text-center px-4 py-2 rounded-lg text-sm font-semibold bg-teal-600 text-white">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
