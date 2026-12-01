import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AlertCircle, Briefcase, Lock, Mail } from "lucide-react";
import { ROLE_HOME_ROUTES, useAuth } from "../context/AuthContext";
import Navbar from "../components/Navbar";

const DEMO_ACCOUNTS = [
  { label: "Super Admin", email: "superadmin@careerscope.demo", pwd: "DevSuper@2026!" },
  { label: "Platform Admin", email: "platformadmin@careerscope.demo", pwd: "DevPlatform@2026!" },
  { label: "Institution Admin", email: "institution@careerscope.demo", pwd: "DevInst@2026!" },
  { label: "Career Counselor", email: "counselor@careerscope.demo", pwd: "DevCounselor@2026!" },
  { label: "Recruiter", email: "recruiter@careerscope.demo", pwd: "DevRecruiter@2026!" },
  { label: "Market Analyst", email: "analyst@careerscope.demo", pwd: "DevAnalyst@2026!" },
  { label: "Student / Candidate", email: "candidate1@careerscope.demo", pwd: "DevStudent@2026!" },
];

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (!email.trim() || !password) {
      setError("Please enter both email and password.");
      return;
    }
    setSubmitting(true);
    try {
      const user = await login(email.trim(), password);
      navigate(ROLE_HOME_ROUTES[user.primary_role_code] || "/dashboard/candidate");
    } catch (err) {
      setError(
        err.response?.data?.message ||
          err.response?.data?.details?.non_field_errors?.[0] ||
          "Sign in failed. Verify your credentials."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />
      <div className="flex-1 flex items-center justify-center px-4 py-10">
        <div className="w-full max-w-4xl grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-8 shadow-sm">
            <div className="flex items-center gap-2 mb-6">
              <span className="w-8 h-8 rounded-lg bg-teal-600 text-white flex items-center justify-center">
                <Briefcase className="w-4 h-4" />
              </span>
              <span className="text-lg font-bold text-slate-900">Sign In to CareerScope</span>
            </div>

            {error && (
              <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-sm text-rose-700 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                  Email Address
                </label>
                <div className="flex items-center gap-2 px-3 py-2.5 rounded-lg border border-slate-300 focus-within:border-teal-500">
                  <Mail className="w-4 h-4 text-slate-400" />
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="you@example.com"
                    className="w-full text-sm focus:outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                  Password
                </label>
                <div className="flex items-center gap-2 px-3 py-2.5 rounded-lg border border-slate-300 focus-within:border-teal-500">
                  <Lock className="w-4 h-4 text-slate-400" />
                  <input
                    type="password"
                    required
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter password"
                    className="w-full text-sm focus:outline-none"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="w-full py-2.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold transition-colors disabled:opacity-60"
              >
                {submitting ? "Signing in..." : "Sign In"}
              </button>
            </form>

            <p className="mt-5 text-xs text-slate-600 text-center">
              New to CareerScope?{" "}
              <Link to="/register" className="text-teal-700 font-semibold hover:underline">
                Create an account
              </Link>
            </p>
          </div>

          {/* Development Demo Credentials Helper */}
          <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
            <h2 className="text-sm font-bold text-slate-900">RBAC Demo Accounts (Dev Only)</h2>
            <p className="text-xs text-slate-500 mt-1 mb-4">
              Click any role below to populate credentials for local testing. Change all passwords before deployment.
            </p>
            <div className="space-y-2">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.email}
                  type="button"
                  onClick={() => {
                    setEmail(acc.email);
                    setPassword(acc.pwd);
                    setError("");
                  }}
                  className="w-full text-left px-3 py-2 rounded-lg border border-slate-200 hover:border-teal-300 hover:bg-teal-50/50 transition-colors"
                >
                  <div className="text-xs font-semibold text-slate-800">{acc.label}</div>
                  <div className="text-[11px] text-slate-500">{acc.email}</div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
