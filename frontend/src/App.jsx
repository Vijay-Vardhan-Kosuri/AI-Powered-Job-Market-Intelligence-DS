import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./routes/ProtectedRoute";

// Public Pages
import HomePage from "./pages/HomePage";
import FindJobsPage from "./pages/FindJobsPage";
import ExploreCareersPage from "./pages/ExploreCareersPage";
import CareerInsightsPage from "./pages/CareerInsightsPage";
import ForEmployersPage from "./pages/ForEmployersPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";

// Candidate Dashboard
import { CandidateOverview, CandidateProfilePage } from "./dashboards/candidate/CandidateOverview";
import { CandidateResumePage, CandidateSkillsPage } from "./dashboards/candidate/CandidateResumeSkills";
import { CandidateRecommendationsPage, CandidateSkillGapPage } from "./dashboards/candidate/CandidateRecommendationsGap";
import {
  CandidateApplicationsPage,
  CandidateLearningPage,
  CandidateNotificationsPage,
  CandidateProgressPage,
  CandidateSavedJobsPage,
  CandidateSettingsConsentPage,
} from "./dashboards/candidate/CandidateJobsLearningSettings";

// Recruiter Dashboard
import {
  RecruiterApplicantsPage,
  RecruiterCandidateSearchPage,
  RecruiterCompanyPage,
  RecruiterJobsPage,
  RecruiterOverview,
} from "./dashboards/recruiter/RecruiterDashboard";

// Institution & Counselor Dashboards
import { InstitutionOverview, InstitutionStudentsPage } from "./dashboards/institution/InstitutionDashboard";
import { CounselorOverview, CounselorWorkspacePage } from "./dashboards/counselor/CounselorDashboard";

// Market Analyst Dashboard
import {
  DatasetManagementPage,
  MarketAnalystOverview,
  SkillTaxonomyManagePage,
} from "./dashboards/analyst/MarketAnalystDashboard";

// Platform Admin & Super Admin Dashboards
import {
  EmployerVerificationPage,
  JobModerationPage,
  PlatformAdminOverview,
  SupportRequestsPage,
} from "./dashboards/admin/PlatformAdminDashboard";
import {
  AdminInstitutionsPage,
  AdminUsersPage,
  AuditAndSecurityPage,
  MLManagementPage,
  RbacMatrixPage,
  SuperAdminOverview,
  SystemConfigPage,
} from "./dashboards/super_admin/SuperAdminDashboard";

export function AppRoutes() {
  return (
    <Routes>
      {/* Public Navigation */}
      <Route path="/" element={<HomePage />} />
      <Route path="/jobs" element={<FindJobsPage />} />
      <Route path="/careers" element={<ExploreCareersPage />} />
      <Route path="/insights" element={<CareerInsightsPage initialTab="overview" />} />
      <Route path="/skill-trends" element={<CareerInsightsPage initialTab="trends" />} />
      <Route path="/employers" element={<ForEmployersPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* Candidate Dashboard */}
      <Route path="/dashboard/candidate" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateOverview /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/profile" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateProfilePage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/resume" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateResumePage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/skills" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateSkillsPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/recommendations" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateRecommendationsPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/skill-gap" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateSkillGapPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/learning" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateLearningPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/saved" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateSavedJobsPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/applications" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateApplicationsPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/progress" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateProgressPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/notifications" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateNotificationsPage /></ProtectedRoute>} />
      <Route path="/dashboard/candidate/settings" element={<ProtectedRoute allowedRoles={["candidate"]}><CandidateSettingsConsentPage /></ProtectedRoute>} />

      {/* Recruiter Dashboard */}
      <Route path="/dashboard/recruiter" element={<ProtectedRoute allowedRoles={["recruiter"]}><RecruiterOverview /></ProtectedRoute>} />
      <Route path="/dashboard/recruiter/company" element={<ProtectedRoute allowedRoles={["recruiter"]}><RecruiterCompanyPage /></ProtectedRoute>} />
      <Route path="/dashboard/recruiter/jobs" element={<ProtectedRoute allowedRoles={["recruiter"]}><RecruiterJobsPage /></ProtectedRoute>} />
      <Route path="/dashboard/recruiter/applicants" element={<ProtectedRoute allowedRoles={["recruiter"]}><RecruiterApplicantsPage /></ProtectedRoute>} />
      <Route path="/dashboard/recruiter/candidates" element={<ProtectedRoute allowedRoles={["recruiter"]}><RecruiterCandidateSearchPage /></ProtectedRoute>} />
      <Route path="/dashboard/recruiter/analytics" element={<ProtectedRoute allowedRoles={["recruiter"]}><RecruiterOverview /></ProtectedRoute>} />

      {/* Institution Admin Dashboard */}
      <Route path="/dashboard/institution" element={<ProtectedRoute allowedRoles={["institution_admin"]}><InstitutionOverview /></ProtectedRoute>} />
      <Route path="/dashboard/institution/students" element={<ProtectedRoute allowedRoles={["institution_admin"]}><InstitutionStudentsPage /></ProtectedRoute>} />
      <Route path="/dashboard/institution/analytics" element={<ProtectedRoute allowedRoles={["institution_admin"]}><InstitutionOverview /></ProtectedRoute>} />

      {/* Career Counselor Dashboard */}
      <Route path="/dashboard/counselor" element={<ProtectedRoute allowedRoles={["career_counselor"]}><CounselorOverview /></ProtectedRoute>} />
      <Route path="/dashboard/counselor/students" element={<ProtectedRoute allowedRoles={["career_counselor"]}><CounselorOverview /></ProtectedRoute>} />
      <Route path="/dashboard/counselor/workspace" element={<ProtectedRoute allowedRoles={["career_counselor"]}><CounselorWorkspacePage /></ProtectedRoute>} />

      {/* Market Intelligence Analyst Dashboard */}
      <Route path="/dashboard/analyst" element={<ProtectedRoute allowedRoles={["market_analyst"]}><MarketAnalystOverview /></ProtectedRoute>} />
      <Route path="/dashboard/analyst/datasets" element={<ProtectedRoute allowedRoles={["market_analyst"]}><DatasetManagementPage /></ProtectedRoute>} />
      <Route path="/dashboard/analyst/ml" element={<ProtectedRoute allowedRoles={["market_analyst"]}><MLManagementPage /></ProtectedRoute>} />
      <Route path="/dashboard/analyst/skills" element={<ProtectedRoute allowedRoles={["market_analyst"]}><SkillTaxonomyManagePage /></ProtectedRoute>} />

      {/* Platform Admin Dashboard */}
      <Route path="/dashboard/platform-admin" element={<ProtectedRoute allowedRoles={["platform_admin"]}><PlatformAdminOverview /></ProtectedRoute>} />
      <Route path="/dashboard/platform-admin/users" element={<ProtectedRoute allowedRoles={["platform_admin"]}><AdminUsersPage /></ProtectedRoute>} />
      <Route path="/dashboard/platform-admin/employers" element={<ProtectedRoute allowedRoles={["platform_admin"]}><EmployerVerificationPage /></ProtectedRoute>} />
      <Route path="/dashboard/platform-admin/jobs" element={<ProtectedRoute allowedRoles={["platform_admin"]}><JobModerationPage /></ProtectedRoute>} />
      <Route path="/dashboard/platform-admin/skills" element={<ProtectedRoute allowedRoles={["platform_admin"]}><SkillTaxonomyManagePage /></ProtectedRoute>} />
      <Route path="/dashboard/platform-admin/support" element={<ProtectedRoute allowedRoles={["platform_admin"]}><SupportRequestsPage /></ProtectedRoute>} />

      {/* Super Admin Dashboard */}
      <Route path="/dashboard/super-admin" element={<ProtectedRoute allowedRoles={["super_admin"]}><SuperAdminOverview /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/users" element={<ProtectedRoute allowedRoles={["super_admin"]}><AdminUsersPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/rbac" element={<ProtectedRoute allowedRoles={["super_admin"]}><RbacMatrixPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/institutions" element={<ProtectedRoute allowedRoles={["super_admin"]}><AdminInstitutionsPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/employers" element={<ProtectedRoute allowedRoles={["super_admin"]}><EmployerVerificationPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/jobs" element={<ProtectedRoute allowedRoles={["super_admin"]}><JobModerationPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/skills" element={<ProtectedRoute allowedRoles={["super_admin"]}><SkillTaxonomyManagePage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/datasets" element={<ProtectedRoute allowedRoles={["super_admin"]}><DatasetManagementPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/ml" element={<ProtectedRoute allowedRoles={["super_admin"]}><MLManagementPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/analytics" element={<ProtectedRoute allowedRoles={["super_admin"]}><SuperAdminOverview /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/config" element={<ProtectedRoute allowedRoles={["super_admin"]}><SystemConfigPage /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/audit" element={<ProtectedRoute allowedRoles={["super_admin"]}><AuditAndSecurityPage mode="audit" /></ProtectedRoute>} />
      <Route path="/dashboard/super-admin/security" element={<ProtectedRoute allowedRoles={["super_admin"]}><AuditAndSecurityPage mode="security" /></ProtectedRoute>} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  );
}
