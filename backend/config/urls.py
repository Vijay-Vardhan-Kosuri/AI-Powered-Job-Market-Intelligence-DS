from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.views import (
    AdminUserManagementView,
    ConsentManagementView,
    LoginView,
    LogoutView,
    MeView,
    NotificationListView,
    NotificationMarkReadView,
    RegisterView,
)
from apps.analytics.views import (
    CandidateAnalyticsView,
    InstitutionAnalyticsView,
    PublicOverviewStatsView,
    RecruiterAnalyticsView,
    SuperAdminAnalyticsView,
)
from apps.audit.views import (
    AuditLogListView,
    SecurityMonitoringView,
    SupportRequestView,
)
from apps.candidates.views import (
    CandidateDashboardSummaryView,
    CandidateProfileView,
    CandidateReportDownloadView,
    CandidateSkillManagementView,
)
from apps.institutions.views import (
    CounselorAssignedStudentsView,
    CounselorNotesSessionsView,
    InstitutionListCreateView,
    InstitutionStudentsView,
)
from apps.jobs.views import (
    CandidateJobApplyView,
    CandidateSavedJobsView,
    JobDetailView,
    JobModerationView,
    JobReportCreateView,
    JobRoleListView,
    PublicJobSearchView,
)
from apps.learning.views import CandidateProgressUpdateView, LearningPathView
from apps.market_intelligence.views import (
    MarketDatasetManageView,
    PublicMarketIntelligenceView,
)
from apps.ml_management.views import MLModelManagementView
from apps.permissions.views import (
    RolePermissionMatrixView,
    SystemConfigurationView,
    UserDirectPermissionView,
)
from apps.recommendations.views import CareerRecommendationView, SkillGapAnalysisView
from apps.recruiters.views import (
    ConsentedCandidateSearchView,
    EmployerVerificationView,
    RecruiterApplicantsView,
    RecruiterCompanyView,
    RecruiterJobManageView,
)
from apps.resumes.views import ResumeDetailView, ResumeUploadAndListView
from apps.skills.views import SkillTaxonomyView

urlpatterns = [
    path("django-admin/", admin.site.urls),
    # Auth & Account
    path("api/v1/auth/register/", RegisterView.as_view(), name="auth-register"),
    path("api/v1/auth/login/", LoginView.as_view(), name="auth-login"),
    path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("api/v1/auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("api/v1/auth/me/", MeView.as_view(), name="auth-me"),
    path("api/v1/notifications/", NotificationListView.as_view(), name="notifications-list"),
    path("api/v1/notifications/read/", NotificationMarkReadView.as_view(), name="notifications-read-all"),
    path("api/v1/notifications/<int:pk>/read/", NotificationMarkReadView.as_view(), name="notifications-read-one"),
    path("api/v1/consent/", ConsentManagementView.as_view(), name="user-consent"),
    # Public Discovery & Market Intelligence
    path("api/v1/public/overview/", PublicOverviewStatsView.as_view(), name="public-overview"),
    path("api/v1/public/jobs/", PublicJobSearchView.as_view(), name="public-jobs"),
    path("api/v1/public/jobs/<int:pk>/", JobDetailView.as_view(), name="job-detail"),
    path("api/v1/public/job-roles/", JobRoleListView.as_view(), name="job-roles"),
    path("api/v1/public/skills/", SkillTaxonomyView.as_view(), name="public-skills"),
    path("api/v1/public/market-intelligence/", PublicMarketIntelligenceView.as_view(), name="public-market-intelligence"),
    # Candidate Module
    path("api/v1/candidate/dashboard/", CandidateDashboardSummaryView.as_view(), name="candidate-dashboard"),
    path("api/v1/candidate/profile/", CandidateProfileView.as_view(), name="candidate-profile"),
    path("api/v1/candidate/skills/", CandidateSkillManagementView.as_view(), name="candidate-skills-add"),
    path("api/v1/candidate/skills/<int:pk>/", CandidateSkillManagementView.as_view(), name="candidate-skills-del"),
    path("api/v1/candidate/report/download/", CandidateReportDownloadView.as_view(), name="candidate-report-pdf"),
    path("api/v1/candidate/analytics/", CandidateAnalyticsView.as_view(), name="candidate-analytics"),
    path("api/v1/resumes/", ResumeUploadAndListView.as_view(), name="resumes-list-upload"),
    path("api/v1/resumes/<int:pk>/", ResumeDetailView.as_view(), name="resumes-detail"),
    path("api/v1/recommendations/", CareerRecommendationView.as_view(), name="career-recommendations"),
    path("api/v1/skill-gap/", SkillGapAnalysisView.as_view(), name="skill-gap"),
    path("api/v1/learning-paths/", LearningPathView.as_view(), name="learning-paths"),
    path("api/v1/learning-progress/", CandidateProgressUpdateView.as_view(), name="learning-progress"),
    path("api/v1/saved-jobs/", CandidateSavedJobsView.as_view(), name="saved-jobs"),
    path("api/v1/saved-jobs/<int:job_id>/", CandidateSavedJobsView.as_view(), name="saved-jobs-toggle"),
    path("api/v1/applications/", CandidateJobApplyView.as_view(), name="candidate-applications"),
    path("api/v1/jobs/<int:job_id>/apply/", CandidateJobApplyView.as_view(), name="job-apply"),
    path("api/v1/jobs/<int:job_id>/report/", JobReportCreateView.as_view(), name="job-report"),
    # Recruiter Module
    path("api/v1/recruiter/company/", RecruiterCompanyView.as_view(), name="recruiter-company"),
    path("api/v1/recruiter/jobs/", RecruiterJobManageView.as_view(), name="recruiter-jobs"),
    path("api/v1/recruiter/jobs/<int:pk>/", RecruiterJobManageView.as_view(), name="recruiter-job-detail"),
    path("api/v1/recruiter/applicants/", RecruiterApplicantsView.as_view(), name="recruiter-applicants"),
    path("api/v1/recruiter/applicants/<int:application_id>/", RecruiterApplicantsView.as_view(), name="recruiter-applicant-update"),
    path("api/v1/recruiter/candidates/", ConsentedCandidateSearchView.as_view(), name="recruiter-candidate-search"),
    path("api/v1/recruiter/analytics/", RecruiterAnalyticsView.as_view(), name="recruiter-analytics"),
    # Institution & Career Counselor Module
    path("api/v1/institutions/", InstitutionListCreateView.as_view(), name="institutions"),
    path("api/v1/institution/students/", InstitutionStudentsView.as_view(), name="institution-students"),
    path("api/v1/institution/analytics/", InstitutionAnalyticsView.as_view(), name="institution-analytics"),
    path("api/v1/counselor/students/", CounselorAssignedStudentsView.as_view(), name="counselor-students"),
    path("api/v1/counselor/workspace/", CounselorNotesSessionsView.as_view(), name="counselor-workspace"),
    # Market Intelligence & ML Management
    path("api/v1/market/datasets/", MarketDatasetManageView.as_view(), name="market-datasets"),
    path("api/v1/ml/models/", MLModelManagementView.as_view(), name="ml-models"),
    # Admin, RBAC, Moderation & Audit
    path("api/v1/admin/users/", AdminUserManagementView.as_view(), name="admin-users"),
    path("api/v1/admin/users/<int:pk>/", AdminUserManagementView.as_view(), name="admin-user-detail"),
    path("api/v1/admin/rbac/", RolePermissionMatrixView.as_view(), name="admin-rbac"),
    path("api/v1/admin/users/<int:user_id>/permissions/", UserDirectPermissionView.as_view(), name="admin-user-perms"),
    path("api/v1/admin/config/", SystemConfigurationView.as_view(), name="admin-config"),
    path("api/v1/admin/employers/", EmployerVerificationView.as_view(), name="admin-employers"),
    path("api/v1/admin/employers/<int:company_id>/", EmployerVerificationView.as_view(), name="admin-employer-verify"),
    path("api/v1/admin/jobs-moderation/", JobModerationView.as_view(), name="admin-jobs-moderation"),
    path("api/v1/admin/jobs-moderation/<int:pk>/", JobModerationView.as_view(), name="admin-job-moderate"),
    path("api/v1/admin/skills/", SkillTaxonomyView.as_view(), name="admin-skills"),
    path("api/v1/admin/skills/<int:pk>/", SkillTaxonomyView.as_view(), name="admin-skill-delete"),
    path("api/v1/admin/analytics/", SuperAdminAnalyticsView.as_view(), name="admin-analytics"),
    path("api/v1/admin/audit-logs/", AuditLogListView.as_view(), name="admin-audit-logs"),
    path("api/v1/admin/security/", SecurityMonitoringView.as_view(), name="admin-security"),
    path("api/v1/support/", SupportRequestView.as_view(), name="support-requests"),
    path("api/v1/support/<int:pk>/", SupportRequestView.as_view(), name="support-request-detail"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
