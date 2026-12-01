import React, { useEffect, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  Activity,
  Award,
  BarChart3,
  Bell,
  Bookmark,
  BookOpen,
  Briefcase,
  Building2,
  CheckSquare,
  Compass,
  Cpu,
  Database,
  FileSearch,
  FileText,
  GraduationCap,
  LayoutDashboard,
  Lock,
  LogOut,
  Menu,
  Search,
  Settings,
  Shield,
  Sliders,
  Target,
  TrendingUp,
  UserCheck,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

const ROLE_MENUS = {
  candidate: [
    { label: "Overview", path: "/dashboard/candidate", icon: LayoutDashboard },
    { label: "My Profile", path: "/dashboard/candidate/profile", icon: Users },
    { label: "Resume Analysis", path: "/dashboard/candidate/resume", icon: FileSearch },
    { label: "My Skills", path: "/dashboard/candidate/skills", icon: Award },
    { label: "Career Recommendations", path: "/dashboard/candidate/recommendations", icon: Compass },
    { label: "Skill Gap Analysis", path: "/dashboard/candidate/skill-gap", icon: Target },
    { label: "Learning Paths", path: "/dashboard/candidate/learning", icon: BookOpen },
    { label: "Find Jobs", path: "/jobs", icon: Search },
    { label: "Saved Jobs", path: "/dashboard/candidate/saved", icon: Bookmark },
    { label: "My Applications", path: "/dashboard/candidate/applications", icon: FileText },
    { label: "Career Progress", path: "/dashboard/candidate/progress", icon: TrendingUp },
    { label: "Notifications", path: "/dashboard/candidate/notifications", icon: Bell },
    { label: "Settings & Consent", path: "/dashboard/candidate/settings", icon: Settings },
  ],
  super_admin: [
    { label: "Overview", path: "/dashboard/super-admin", icon: LayoutDashboard },
    { label: "User Management", path: "/dashboard/super-admin/users", icon: Users },
    { label: "Role & Permissions", path: "/dashboard/super-admin/rbac", icon: Shield },
    { label: "Institutions", path: "/dashboard/super-admin/institutions", icon: GraduationCap },
    { label: "Employer Verification", path: "/dashboard/super-admin/employers", icon: Building2 },
    { label: "Job Moderation", path: "/dashboard/super-admin/jobs", icon: Briefcase },
    { label: "Skill Taxonomy", path: "/dashboard/super-admin/skills", icon: Award },
    { label: "Market Intelligence", path: "/insights", icon: TrendingUp },
    { label: "Dataset Management", path: "/dashboard/super-admin/datasets", icon: Database },
    { label: "ML Model Management", path: "/dashboard/super-admin/ml", icon: Cpu },
    { label: "Platform Analytics", path: "/dashboard/super-admin/analytics", icon: BarChart3 },
    { label: "System Configuration", path: "/dashboard/super-admin/config", icon: Sliders },
    { label: "Audit Logs", path: "/dashboard/super-admin/audit", icon: Activity },
    { label: "Security Monitoring", path: "/dashboard/super-admin/security", icon: Lock },
  ],
  platform_admin: [
    { label: "Operations Overview", path: "/dashboard/platform-admin", icon: LayoutDashboard },
    { label: "Account Management", path: "/dashboard/platform-admin/users", icon: Users },
    { label: "Verify Employers", path: "/dashboard/platform-admin/employers", icon: Building2 },
    { label: "Job Moderation", path: "/dashboard/platform-admin/jobs", icon: CheckSquare },
    { label: "Skill Taxonomy", path: "/dashboard/platform-admin/skills", icon: Award },
    { label: "Support & Moderation", path: "/dashboard/platform-admin/support", icon: FileText },
  ],
  institution_admin: [
    { label: "Placement Overview", path: "/dashboard/institution", icon: LayoutDashboard },
    { label: "Student Directory", path: "/dashboard/institution/students", icon: GraduationCap },
    { label: "Placement Analytics", path: "/dashboard/institution/analytics", icon: BarChart3 },
  ],
  career_counselor: [
    { label: "Counselor Overview", path: "/dashboard/counselor", icon: LayoutDashboard },
    { label: "Assigned Students", path: "/dashboard/counselor/students", icon: UserCheck },
    { label: "Notes & Sessions", path: "/dashboard/counselor/workspace", icon: BookOpen },
  ],
  recruiter: [
    { label: "Recruiter Overview", path: "/dashboard/recruiter", icon: LayoutDashboard },
    { label: "Company Profile", path: "/dashboard/recruiter/company", icon: Building2 },
    { label: "Job Postings", path: "/dashboard/recruiter/jobs", icon: Briefcase },
    { label: "Applicants Pipeline", path: "/dashboard/recruiter/applicants", icon: Users },
    { label: "Candidate Search", path: "/dashboard/recruiter/candidates", icon: Search },
    { label: "Recruitment Analytics", path: "/dashboard/recruiter/analytics", icon: BarChart3 },
  ],
  market_analyst: [
    { label: "Analyst Overview", path: "/dashboard/analyst", icon: LayoutDashboard },
    { label: "Dataset Management", path: "/dashboard/analyst/datasets", icon: Database },
    { label: "Market Trends & Clusters", path: "/insights", icon: TrendingUp },
    { label: "ML Evaluation Reports", path: "/dashboard/analyst/ml", icon: Cpu },
    { label: "Skill Taxonomy", path: "/dashboard/analyst/skills", icon: Award },
  ],
};

export default function DashboardLayout({ title, subtitle, children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    api
      .get("/notifications/")
      .then((res) => {
        const items = res.data?.results || res.data || [];
        setUnreadCount(items.filter((n) => !n.is_read).length);
      })
      .catch(() => {});
  }, []);

  const menuItems = ROLE_MENUS[user?.primary_role_code] || ROLE_MENUS.candidate;

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const navContent = (
    <div className="flex flex-col h-full">
      <div className="h-16 px-5 flex items-center justify-between border-b border-slate-200">
        <Link to="/" className="flex items-center gap-2">
          <span className="inline-flex items-center justify-center w-8 h-8 rounded-lg bg-teal-600 text-white">
            <Briefcase className="w-4 h-4" />
          </span>
          <span className="text-lg font-bold text-slate-900">
            Career<span className="text-teal-600">Scope</span>
          </span>
        </Link>
        <button
          className="lg:hidden p-1 rounded text-slate-500"
          onClick={() => setSidebarOpen(false)}
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="px-4 py-3 border-b border-slate-100 bg-slate-50/70">
        <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
          Workspace Role
        </div>
        <div className="text-xs font-semibold text-teal-700 capitalize mt-0.5">
          {(user?.primary_role_code || "candidate").replace(/_/g, " ")}
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {menuItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path.split("/").length <= 3}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-teal-50 text-teal-700 border border-teal-200"
                    : "text-slate-700 hover:bg-slate-100 hover:text-slate-900"
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span className="truncate">{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="p-3 border-t border-slate-200">
        <button
          onClick={handleLogout}
          className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium text-slate-600 hover:bg-slate-100 hover:text-slate-900"
        >
          <LogOut className="w-4 h-4" />
          <span>Sign Out</span>
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 bg-white border-r border-slate-200 shrink-0">
        <div className="sticky top-0 h-screen">{navContent}</div>
      </aside>

      {/* Mobile Drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 bg-white h-full shadow-xl">{navContent}</div>
          <div
            className="flex-1 bg-slate-900/40"
            onClick={() => setSidebarOpen(false)}
          />
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 bg-white border-b border-slate-200 px-4 sm:px-6 flex items-center justify-between sticky top-0 z-30">
          <div className="flex items-center gap-3 min-w-0">
            <button
              className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="min-w-0">
              <h1 className="text-base sm:text-lg font-bold text-slate-900 truncate">
                {title || "Dashboard"}
              </h1>
              {subtitle && (
                <p className="text-xs text-slate-500 truncate hidden sm:block">
                  {subtitle}
                </p>
              )}
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to="/jobs"
              className="hidden sm:inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-teal-700 px-2.5 py-1.5 rounded-lg hover:bg-slate-50"
            >
              <Search className="w-3.5 h-3.5" />
              <span>Job Portal</span>
            </Link>
            <Link
              to={
                user?.primary_role_code === "candidate"
                  ? "/dashboard/candidate/notifications"
                  : "#"
              }
              className="relative p-2 rounded-lg text-slate-600 hover:bg-slate-100"
              title="Notifications"
            >
              <Bell className="w-4 h-4" />
              {unreadCount > 0 && (
                <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-teal-600" />
              )}
            </Link>
            <div className="flex items-center gap-2 pl-2 border-l border-slate-200">
              <div className="w-8 h-8 rounded-full bg-teal-600 text-white text-xs font-bold flex items-center justify-center">
                {user?.initials || "CS"}
              </div>
              <div className="hidden sm:block text-left">
                <div className="text-xs font-semibold text-slate-800 leading-tight">
                  {user?.full_name}
                </div>
                <div className="text-[11px] text-slate-500 leading-tight">
                  {user?.email}
                </div>
              </div>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
