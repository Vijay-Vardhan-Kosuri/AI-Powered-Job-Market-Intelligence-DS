# CareerScope – Team Git Branching, Commits & Pull Request Plan (108 PRs / 119 Commits)

This document defines a conflict-free, branch-per-feature workflow for a **3-developer team** targeting **100+ meaningful commits and 100+ meaningful Pull Requests** while building **CareerScope**.

---

## 1. Team Ownership & Conflict-Free Branching Rules

To ensure each teammate works independently without disturbing others' branches:

| Developer | Role & Focus Areas | Owned Directories / Files | Branch Prefix |
|---|---|---|---|
| **Developer 1 (Team Lead)** | MySQL Database Design, Migrations, Resume Processing, Data Science & ML Engine, Seed Datasets | `scripts/`, `datasets/`, `ml_engine/`, `backend/apps/*/models.py`, `backend/apps/*/migrations/`, `backend/apps/resumes/services.py`, `backend/apps/recommendations/services.py`, `backend/apps/accounts/management/commands/seed_careerscope.py` | `lead/...` |
| **Developer 2 (Backend)** | Django Config, JWT Auth, RBAC Matrix, API Endpoints, Data Isolation, Security, Backend Tests | `backend/config/`, `backend/apps/*/serializers.py`, `backend/apps/*/views.py`, `backend/apps/permissions/services.py`, `backend/apps/permissions/drf_permissions.py`, `backend/apps/audit/services.py`, `backend/tests/` | `backend/...` |
| **Developer 3 (Frontend)** | React + Vite Setup, Tailwind UI, Public Pages, Recharts Analytics, 7 Role Dashboards, Vitest Tests | `frontend/index.html`, `frontend/package.json`, `frontend/tailwind.config.js`, `frontend/vite.config.js`, `frontend/src/` | `frontend/...` |

### Branching Rules
1. Always branch from updated `main`: `git checkout main && git pull origin main && git checkout -b <branch-name>`.
2. Keep every PR scoped to the listed files so parallel branches never touch the same file.
3. Use Conventional Commits (`feat:`, `fix:`, `perf:`, `test:`, `docs:`, `chore:`) and merge via **Squash & Merge** or **Rebase & Merge** after peer review.
4. **Combined Totals**:
   - **Developer 1 (Team Lead)**: **36 Pull Requests** / **42 Commits**
   - **Developer 2 (Backend)**: **36 Pull Requests** / **39 Commits**
   - **Developer 3 (Frontend)**: **36 Pull Requests** / **38 Commits**
   - **Grand Total**: **108 Pull Requests** and **119 Meaningful Commits**

---

## 2. Developer 1 (Team Lead) — Database, Resume Processing & ML Engine (36 PRs, 42 Commits)

### Part A: MySQL Database Schema & Migrations (14 PRs / 17 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **L-01** | `lead/db-mysql-init-script` | Initialize MySQL 8 schema & environment template | `chore(db): add MySQL 8.0 utf8mb4 database setup script`<br>`chore(env): add .env.example and .gitignore for CareerScope` | `scripts/setup_mysql.sql`, `.env.example`, `.gitignore` |
| **L-02** | `lead/db-users-notifications-consent` | Add custom User, Notification, Consent & LoginAttempt models | `feat(db): define custom User, Notification, UserConsentRecord, and LoginAttempt tables` | `backend/apps/accounts/models.py` |
| **L-03** | `lead/db-rbac-roles-permissions` | Add normalized RBAC Role, Permission & Config tables | `feat(db): add Role, Permission, RolePermission, UserRole, and UserPermission models`<br>`feat(db): add SystemConfiguration and ModuleToggle tables` | `backend/apps/permissions/models.py` |
| **L-04** | `lead/db-audit-support-models` | Add immutable AuditLog & SupportRequest models | `feat(db): create AuditLog and SupportRequest tables for compliance tracking` | `backend/apps/audit/models.py` |
| **L-05** | `lead/db-skill-taxonomy-models` | Add SkillCategory & standardized Skill taxonomy models | `feat(db): add SkillCategory and Skill models with aliases and demand index` | `backend/apps/skills/models.py` |
| **L-06** | `lead/db-institutions-counseling-models` | Add Institution, CounselorAssignment, Note & Session models | `feat(db): model institutions, counselor assignments, notes, and sessions` | `backend/apps/institutions/models.py` |
| **L-07** | `lead/db-candidate-profiles-skills` | Add StudentProfile & evidence-backed CandidateSkill models | `feat(db): add StudentProfile and CandidateSkill models without assumed proficiency` | `backend/apps/candidates/models.py` |
| **L-08** | `lead/db-company-recruiter-models` | Add CompanyProfile & RecruiterProfile models | `feat(db): add CompanyProfile verification and RecruiterProfile models` | `backend/apps/recruiters/models.py` |
| **L-09** | `lead/db-jobs-roles-applications` | Add JobRole, Job, Required/Preferred Skills, SavedJob & Applications | `feat(db): model JobRole, Job, skill weights, JobApplication, SavedJob, and JobReport` | `backend/apps/jobs/models.py` |
| **L-10** | `lead/db-resume-analysis-models` | Add Resume, ResumeAnalysis & ExtractedSkill models | `feat(db): add Resume, ResumeAnalysis, and ExtractedSkill storage tables` | `backend/apps/resumes/models.py` |
| **L-11** | `lead/db-recommendations-skillgap-models` | Add CareerRecommendation & SkillGapAnalysis models | `feat(db): create CareerRecommendation breakdown and SkillGapAnalysis models` | `backend/apps/recommendations/models.py` |
| **L-12** | `lead/db-learning-paths-progress-models` | Add LearningResource, LearningPath & CandidateProgress models | `feat(db): add LearningResource, LearningPath, and CandidateProgress tracking tables` | `backend/apps/learning/models.py` |
| **L-13** | `lead/db-market-intelligence-models` | Add JobMarketDataset, SkillDemandRecord & ClusterSummary models | `feat(db): model JobMarketDataset, SkillDemandRecord, and SkillClusterSummary` | `backend/apps/market_intelligence/models.py` |
| **L-14** | `lead/db-ml-registry-and-migrations` | Add MLModel, TrainingHistory & generate initial Django migrations | `feat(db): add MLModel and ModelTrainingHistory registry tables`<br>`chore(db): generate 0001_initial migrations across all 13 database apps` | `backend/apps/ml_management/models.py`, `backend/apps/*/migrations/0001_initial.py` |

### Part B: Resume Processing & NLP Skill Extraction (7 PRs / 8 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **L-15** | `lead/nlp-text-preprocessing` | Implement text normalization & stopword cleaner | `feat(nlp): implement clean_text, normalize_for_nlp, and line extractor` | `ml_engine/preprocessing/text_cleaner.py` |
| **L-16** | `lead/resume-pdf-extractor` | Implement PDF text extraction using pdfplumber | `feat(resume): add extract_text_from_pdf supporting multi-page resumes` | `ml_engine/resume_parser/extractor.py` |
| **L-17** | `lead/resume-docx-extractor` | Implement DOCX paragraph & table extraction using python-docx | `feat(resume): add extract_text_from_docx parsing paragraphs and tables` | `ml_engine/resume_parser/extractor.py` |
| **L-18** | `lead/resume-section-parser` | Add regex & heuristic parser for education, certs, projects & exp | `feat(resume): implement parse_resume_sections with degree, cert, and years detection` | `ml_engine/resume_parser/extractor.py` |
| **L-19** | `lead/nlp-skill-extractor` | Build boundary-aware NLP taxonomy & alias skill extractor | `feat(nlp): implement boundary-safe regex skill matching for C++, C#, Node.js, and aliases` | `ml_engine/skill_extraction/extractor.py` |
| **L-20** | `lead/resume-pipeline-persistence` | Integrate resume parser & skill extraction into Django service layer | `feat(resumes): implement process_uploaded_resume and transactional persistence`<br>`fix(resumes): ensure extracted skills leave proficiency null without evidence` | `backend/apps/resumes/services.py` |
| **L-21** | `lead/resume-primary-flag-handling` | Handle primary resume rotation and re-analysis persistence | `feat(resumes): rotate primary resume flags and re-sync CandidateSkill records` | `backend/apps/resumes/services.py` |

### Part C: Data Science, Recommendation Engine & ML Pipeline (10 PRs / 11 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **L-22** | `lead/ml-evaluation-metrics` | Implement held-out classification evaluation metrics | `feat(ml): add accuracy, weighted precision, recall, F1, and confusion matrix evaluator` | `ml_engine/evaluation/metrics.py` |
| **L-23** | `lead/ml-resume-classifier-train` | Implement TF-IDF + multi-algorithm resume classifier training | `feat(ml): build train_resume_classifier supporting LogisticRegression, RF, and MultinomialNB` | `ml_engine/classification/classifier.py` |
| **L-24** | `lead/ml-resume-classifier-fallback` | Add classifier inference and deterministic keyword fallback | `feat(ml): implement predict_resume_role with joblib artifact loading and keyword fallback` | `ml_engine/classification/classifier.py` |
| **L-25** | `lead/ml-tfidf-similarity-engine` | Implement TF-IDF cosine similarity with Jaccard fallback | `feat(rec): implement compute_text_similarity with sparse fallback handling` | `ml_engine/recommendation/engine.py` |
| **L-26** | `lead/ml-weighted-recommender` | Implement explainable 5-factor career compatibility scorer | `feat(rec): build score_candidate_for_target with component weights and explanations` | `ml_engine/recommendation/engine.py` |
| **L-27** | `lead/rec-superadmin-weight-service` | Connect recommendation engine to Super Admin SystemConfiguration | `feat(rec): load dynamic recommendation weights from SystemConfiguration` | `backend/apps/recommendations/services.py` |
| **L-28** | `lead/rec-skill-gap-calculator` | Implement target-role skill gap and readiness calculator | `feat(rec): add compute_skill_gap_for_role categorizing required, optional, and high-demand gaps` | `backend/apps/recommendations/services.py` |
| **L-29** | `lead/ml-kmeans-clustering` | Implement K-Means clustering with interpretable track labels | `feat(ml): build cluster_job_market_profiles generating human-readable cluster summaries` | `ml_engine/clustering/clusterer.py` |
| **L-30** | `lead/ds-time-series-trend-analyzer` | Build Pandas/NumPy monthly demand & emerging skill growth analyzer | `feat(ds): implement analyze_skill_trends for time-series, industry, and location metrics`<br>`feat(ds): compute early-vs-recent period growth percentage for emerging skills` | `ml_engine/trend_analysis/analyzer.py` |
| **L-31** | `lead/ml-stratified-split-guard` | Harden train/test stratified splitting for small class counts | `fix(ml): guard stratified train_test_split when test count is below class count` | `ml_engine/classification/classifier.py` |

### Part D: Seed Datasets, Initial Model Training & Docs (5 PRs / 6 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **L-32** | `lead/seed-skills-roles-resources` | Seed 105+ standardized skills, 32 job roles & learning resources | `feat(seed): add 10-category skill taxonomy, 32 roles, and learning resources` | `backend/apps/accounts/management/commands/seed_careerscope.py` |
| **L-33** | `lead/seed-rbac-demo-accounts` | Seed 7 role demo accounts, institutions & companies | `feat(seed): create 7 RBAC demo accounts, 2 isolated institutions, and 10 companies` | `backend/apps/accounts/management/commands/seed_careerscope.py` |
| **L-34** | `lead/seed-54-jobs-and-resumes` | Seed 54 sample job postings, synthetic resumes & counselor notes | `feat(seed): generate 54 sample job descriptions, candidate resumes, and applications` | `backend/apps/accounts/management/commands/seed_careerscope.py` |
| **L-35** | `lead/seed-market-csv-and-trends` | Add 6-month market demand dataset & sample CSV import file | `feat(data): add sample_market_demand_import.csv and seed 6-month SkillDemandRecords`<br>`feat(ml): train initial LogisticRegression model and K-Means clusters during seed` | `datasets/sample_market_demand_import.csv`, `backend/apps/accounts/management/commands/seed_careerscope.py` |
| **L-36** | `lead/docs-architecture-and-readme` | Document system architecture, MySQL setup & dev credentials | `docs: add ARCHITECTURE.md and README.md with setup and demo credentials` | `documentation/ARCHITECTURE.md`, `README.md` |

---

## 3. Developer 2 (Backend) — Django, DRF, RBAC, APIs & Testing (36 PRs, 39 Commits)

### Part A: Django Core, JWT Auth & Security Hardening (6 PRs / 7 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **B-01** | `backend/core-settings-pymysql` | Configure Django settings, PyMySQL shim, CORS & security headers | `feat(core): configure settings.py, PyMySQL driver shim, CORS, and XSS/frame headers` | `backend/config/__init__.py`, `backend/config/settings.py`, `backend/manage.py`, `backend/requirements.txt` |
| **B-02** | `backend/core-exception-handler` | Add centralized DRF JSON exception handler and WSGI/ASGI entrypoints | `feat(core): add custom_exception_handler for uniform API error payloads` | `backend/config/exceptions.py`, `backend/config/wsgi.py`, `backend/config/asgi.py` |
| **B-03** | `backend/auth-register-login-jwt` | Implement JWT registration, login, throttling & failed attempt logging | `feat(auth): implement RegisterView, LoginView, and LoginAttempt security tracking` | `backend/apps/accounts/serializers.py`, `backend/apps/accounts/views.py` |
| **B-04** | `backend/auth-logout-blacklist-me` | Implement token-blacklisting logout and user profile endpoint | `feat(auth): add LogoutView with RefreshToken blacklisting and MeView` | `backend/apps/accounts/views.py` |
| **B-05** | `backend/accounts-notifications-api` | Add user notifications list and mark-as-read APIs | `feat(accounts): add NotificationListView and NotificationMarkReadView endpoints` | `backend/apps/accounts/views.py`, `backend/apps/accounts/serializers.py` |
| **B-06** | `backend/accounts-consent-api` | Add granular user consent management synced with candidate flags | `feat(privacy): implement ConsentManagementView for resume and search visibility`<br>`feat(audit): log consent grant/revocation events` | `backend/apps/accounts/views.py` |

### Part B: RBAC Engine, Super Admin Protection & Audit APIs (6 PRs / 6 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **B-07** | `backend/rbac-catalog-resolver` | Implement RBAC role/permission catalog & effective permission resolver | `feat(rbac): add 30-permission catalog, role mappings, and user override resolution` | `backend/apps/permissions/services.py` |
| **B-08** | `backend/rbac-drf-permission-classes` | Add DRF permission classes enforcing backend authorization | `feat(rbac): implement HasCareerScopePermission, HasRoleAccess, and IsSuperAdminOnly` | `backend/apps/permissions/drf_permissions.py` |
| **B-09** | `backend/audit-logging-service` | Add centralized AuditLog writer and IP extraction utility | `feat(audit): implement log_audit_event service and client IP extraction` | `backend/apps/audit/services.py` |
| **B-10** | `backend/admin-user-management-api` | Build user CRUD API with protected Super Admin safeguards | `feat(admin): add AdminUserManagementView preventing lower admins from modifying Super Admin` | `backend/apps/accounts/views.py` |
| **B-11** | `backend/admin-rbac-config-api` | Add RBAC matrix, direct user permission & system config APIs | `feat(admin): add RolePermissionMatrixView, UserDirectPermissionView, and SystemConfigurationView` | `backend/apps/permissions/views.py` |
| **B-12** | `backend/audit-security-support-api` | Add audit logs, failed login monitoring & support ticket APIs | `feat(security): add AuditLogListView, SecurityMonitoringView, and SupportRequestView` | `backend/apps/audit/views.py` |

### Part C: Candidate, Resume, Recommendation & Learning APIs (7 PRs / 7 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **B-13** | `backend/skills-taxonomy-api` | Add public skill taxonomy read and admin skill CRUD API | `feat(skills): implement SkillTaxonomyView with category filter and search` | `backend/apps/skills/views.py` |
| **B-14** | `backend/candidate-profile-skills-api` | Add candidate profile editor & manual skill/evidence management | `feat(candidates): implement CandidateProfileView and CandidateSkillManagementView` | `backend/apps/candidates/views.py` |
| **B-15** | `backend/candidate-dashboard-summary` | Add dynamic candidate dashboard KPI & readiness endpoint | `feat(candidates): add CandidateDashboardSummaryView calculating live readiness score` | `backend/apps/candidates/views.py` |
| **B-16** | `backend/candidate-pdf-report-export` | Implement downloadable PDF career analysis report generator | `feat(candidates): add CandidateReportDownloadView using ReportLab` | `backend/apps/candidates/views.py` |
| **B-17** | `backend/resume-upload-validation-api` | Add PDF/DOCX size & extension validated resume upload endpoint | `feat(resumes): implement ResumeUploadAndListView and ResumeDetailView with 5MB limit` | `backend/apps/resumes/views.py` |
| **B-18** | `backend/recommendations-skillgap-api` | Add career recommendations & target-role skill-gap endpoints | `feat(recommendations): add CareerRecommendationView and SkillGapAnalysisView` | `backend/apps/recommendations/views.py` |
| **B-19** | `backend/learning-paths-progress-api` | Add personalized learning roadmap & progress status APIs | `feat(learning): add LearningPathView and CandidateProgressUpdateView` | `backend/apps/learning/views.py` |

### Part D: Job Portal, Recruiter Isolation & Application APIs (6 PRs / 6 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **B-20** | `backend/public-jobs-search-api` | Build multi-filter job search & job role directory endpoints | `feat(jobs): add PublicJobSearchView, JobDetailView, and JobRoleListView` | `backend/apps/jobs/views.py` |
| **B-21** | `backend/candidate-save-apply-api` | Implement saved jobs toggle, job apply & recruiter notifications | `feat(jobs): add CandidateSavedJobsView and CandidateJobApplyView with match scoring` | `backend/apps/jobs/views.py` |
| **B-22** | `backend/jobs-moderation-reports-api` | Add job approval/rejection moderation and job reporting endpoints | `feat(moderation): add JobModerationView and JobReportCreateView` | `backend/apps/jobs/views.py` |
| **B-23** | `backend/recruiter-company-jobs-api` | Build employer-isolated company profile & job posting CRUD APIs | `feat(recruiters): add RecruiterCompanyView and RecruiterJobManageView` | `backend/apps/recruiters/views.py` |
| **B-24** | `backend/recruiter-applicants-pipeline` | Build employer-isolated applicant review & shortlisting API | `feat(recruiters): add RecruiterApplicantsView with status updates and notifications` | `backend/apps/recruiters/views.py` |
| **B-25** | `backend/recruiter-consented-search-verify` | Add consented candidate search & employer verification APIs | `feat(recruiters): enforce recruiter_search_consent in search and add EmployerVerificationView` | `backend/apps/recruiters/views.py` |

### Part E: Institution, Counselor, Market Intelligence & ML APIs (6 PRs / 7 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **B-26** | `backend/institution-isolated-students-api` | Implement institution-isolated student directory & registration API | `feat(institutions): add InstitutionListCreateView and isolated InstitutionStudentsView` | `backend/apps/institutions/views.py` |
| **B-27** | `backend/counselor-isolated-workspace-api` | Implement assignment-isolated counselor students, notes & sessions API | `feat(counseling): add CounselorAssignedStudentsView and CounselorNotesSessionsView` | `backend/apps/institutions/views.py` |
| **B-28** | `backend/market-intelligence-public-api` | Add public market trends, category/location/cluster API | `feat(market): implement PublicMarketIntelligenceView backed by stored datasets` | `backend/apps/market_intelligence/views.py` |
| **B-29** | `backend/market-dataset-import-cluster-api` | Add CSV dataset import, cleaning & K-Means execution API | `feat(market): add MarketDatasetManageView supporting CSV upload and clustering triggers` | `backend/apps/market_intelligence/views.py` |
| **B-30** | `backend/ml-model-training-eval-api` | Add ML model registry, training trigger & confusion matrix API | `feat(ml-api): add MLModelManagementView for held-out training and evaluation history` | `backend/apps/ml_management/views.py` |
| **B-31** | `backend/analytics-and-url-routing` | Add role-specific analytics views & wire full API URL routing | `feat(analytics): add public, Super Admin, Institution, Recruiter, and Candidate analytics`<br>`feat(urls): wire all /api/v1/ endpoints in config/urls.py` | `backend/apps/analytics/views.py`, `backend/config/urls.py` |

### Part F: Backend Automated Testing Suite (5 PRs / 6 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **B-32** | `backend/test-config-and-auth` | Add pytest config and authentication/deactivation tests | `test(auth): verify registration, JWT login, and deactivated account rejection` | `backend/pytest.ini`, `backend/tests/test_careerscope.py` |
| **B-33** | `backend/test-rbac-superadmin-guards` | Add RBAC permission boundary & Super Admin protection tests | `test(rbac): verify Platform Admin cannot modify Super Admin or protected configs` | `backend/tests/test_careerscope.py` |
| **B-34** | `backend/test-tenant-data-isolation` | Add Institution, Counselor & Recruiter isolation tests | `test(isolation): verify cross-institution, unassigned student, and consent boundaries` | `backend/tests/test_careerscope.py` |
| **B-35** | `backend/test-resume-docx-recommendations` | Add DOCX upload, extraction, no-assumed-proficiency & rec tests | `test(ml): test DOCX resume parsing, skill extraction, recommendations, and skill gaps` | `backend/tests/test_careerscope.py` |
| **B-36** | `backend/test-e2e-apply-and-ml-training` | Add end-to-end job apply, shortlisting & ML training tests | `test(e2e): verify job creation, candidate apply, recruiter shortlisting, and ML training`<br>`fix(settings): use valid Django PBKDF2PasswordHasher in PASSWORD_HASHERS` | `backend/tests/test_careerscope.py`, `backend/config/settings.py` |

---

## 4. Developer 3 (Frontend) — React, Vite, Tailwind, Recharts & Dashboards (36 PRs, 38 Commits)

### Part A: Frontend Core, Auth Context & Layout Shell (5 PRs / 6 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **F-01** | `frontend/setup-vite-tailwind` | Initialize React + Vite + Tailwind CSS + Lucide + Recharts | `chore(frontend): configure package.json, Vite proxy, Tailwind theme, and index.css` | `frontend/package.json`, `frontend/index.html`, `frontend/vite.config.js`, `frontend/tailwind.config.js`, `frontend/postcss.config.js`, `frontend/src/index.css` |
| **F-02** | `frontend/api-axios-jwt-refresh` | Build Axios client with JWT Bearer & automatic token refresh queue | `feat(api): configure Axios interceptors with automatic refresh token rotation` | `frontend/src/services/api.js` |
| **F-03** | `frontend/auth-context-protected-routes` | Implement AuthContext, role routing map & ProtectedRoute guard | `feat(auth): add AuthProvider, useAuth hook, and ProtectedRoute role enforcement` | `frontend/src/context/AuthContext.jsx`, `frontend/src/routes/ProtectedRoute.jsx` |
| **F-04** | `frontend/public-navbar-footer` | Build Indeed-inspired clean Navbar, Footer & JobCard components | `feat(ui): create responsive Navbar, Footer, and JobCard using Lucide icons` | `frontend/src/components/Navbar.jsx`, `frontend/src/components/Footer.jsx`, `frontend/src/components/JobCard.jsx` |
| **F-05** | `frontend/dashboard-layout-shell` | Implement 7-role sidebar DashboardLayout with notifications & avatar | `feat(layout): build DashboardLayout with role-specific menus and initials avatar`<br>`feat(layout): add mobile slide-over navigation drawer` | `frontend/src/layouts/DashboardLayout.jsx` |

### Part B: Public Pages & Market Intelligence Visualizations (8 PRs / 8 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **F-06** | `frontend/public-homepage-hero` | Build Homepage hero, 3-field job search bar & trending searches | `feat(home): implement Indeed-inspired hero search bar and trending searches` | `frontend/src/pages/HomePage.jsx` |
| **F-07** | `frontend/public-homepage-sections` | Add platform stats, categories, recent jobs & ML showcase sections | `feat(home): connect HomePage metrics, categories, recent jobs, and resume CTA` | `frontend/src/pages/HomePage.jsx` |
| **F-08** | `frontend/public-find-jobs-filters` | Build Find Jobs page with multi-criteria search & filter bar | `feat(jobs): implement FindJobsPage filters for skill, location, mode, salary, and sort` | `frontend/src/pages/FindJobsPage.jsx` |
| **F-09** | `frontend/public-job-detail-drawer` | Add Job Detail panel with compatibility breakdown, save, apply & report | `feat(jobs): add job detail drawer with explainable match breakdown and apply flow` | `frontend/src/pages/FindJobsPage.jsx` |
| **F-10** | `frontend/public-explore-careers` | Build Explore Careers directory across 32 standardized job roles | `feat(careers): create ExploreCareersPage with salary bands, clusters, and role search` | `frontend/src/pages/ExploreCareersPage.jsx` |
| **F-11** | `frontend/public-insights-charts-top` | Build Career Insights & Skill Trends Recharts (Top 10 & Time Series) | `feat(insights): add Recharts Top 10 Demanded Skills and monthly Skill Demand charts` | `frontend/src/pages/CareerInsightsPage.jsx` |
| **F-12** | `frontend/public-insights-charts-clusters` | Add Category, Location, Emerging Growth & K-Means Cluster cards | `feat(insights): add industry/location filters, emerging skills, and K-Means cluster cards` | `frontend/src/pages/CareerInsightsPage.jsx` |
| **F-13** | `frontend/public-employers-auth-pages` | Build For Employers, Sign In (with dev role switcher) & Register pages | `feat(pages): implement ForEmployersPage, LoginPage, and RegisterPage with validation` | `frontend/src/pages/ForEmployersPage.jsx`, `frontend/src/pages/LoginPage.jsx`, `frontend/src/pages/RegisterPage.jsx` |

### Part C: Candidate Dashboard (9 PRs / 9 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **F-14** | `frontend/candidate-overview-dashboard` | Build Candidate Overview KPIs, role chart, missing skills & PDF export | `feat(candidate): implement CandidateOverview with Recharts and PDF report download` | `frontend/src/dashboards/candidate/CandidateOverview.jsx` |
| **F-15** | `frontend/candidate-profile-editor` | Build Candidate Profile form with real-time completion percentage | `feat(candidate): add CandidateProfilePage form and completion indicator` | `frontend/src/dashboards/candidate/CandidateOverview.jsx` |
| **F-16** | `frontend/candidate-resume-upload-ui` | Build PDF/DOCX Resume Upload & structured analysis report view | `feat(candidate): implement CandidateResumePage with file/text upload and section display` | `frontend/src/dashboards/candidate/CandidateResumeSkills.jsx` |
| **F-17** | `frontend/candidate-skills-evidence-ui` | Build categorized My Skills manager with optional proficiency evidence | `feat(candidate): add CandidateSkillsPage for adding, verifying, and removing skills` | `frontend/src/dashboards/candidate/CandidateResumeSkills.jsx` |
| **F-18** | `frontend/candidate-recommendations-ui` | Build Career Recommendations view with explainable score breakdown | `feat(candidate): create CandidateRecommendationsPage showing 5-factor match reasons` | `frontend/src/dashboards/candidate/CandidateRecommendationsGap.jsx` |
| **F-19** | `frontend/candidate-skill-gap-charts` | Build interactive Target Role Skill Gap Analysis with Recharts | `feat(candidate): add CandidateSkillGapPage with role selector and coverage BarChart` | `frontend/src/dashboards/candidate/CandidateRecommendationsGap.jsx` |
| **F-20** | `frontend/candidate-learning-paths-ui` | Build Learning Paths roadmap with interactive status tracking | `feat(candidate): implement CandidateLearningPage with status toggles and project ideas` | `frontend/src/dashboards/candidate/CandidateJobsLearningSettings.jsx` |
| **F-21** | `frontend/candidate-saved-apps-progress` | Build Saved Jobs, My Applications & Career Progress views | `feat(candidate): add SavedJobs, Applications table, and CareerProgress analytics` | `frontend/src/dashboards/candidate/CandidateJobsLearningSettings.jsx` |
| **F-22** | `frontend/candidate-notifications-consent` | Build Candidate Notifications & Privacy Consent Controls view | `feat(candidate): add Notifications inbox and CandidateSettingsConsentPage toggles` | `frontend/src/dashboards/candidate/CandidateJobsLearningSettings.jsx` |

### Part D: Recruiter, Institution & Career Counselor Dashboards (6 PRs / 6 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **F-23** | `frontend/recruiter-overview-analytics` | Build Recruiter Overview KPIs & applicant skill Recharts | `feat(recruiter): implement RecruiterOverview with job performance and skill charts` | `frontend/src/dashboards/recruiter/RecruiterDashboard.jsx` |
| **F-24** | `frontend/recruiter-company-jobs-ui` | Build Recruiter Company Profile & Job Posting manager | `feat(recruiter): add RecruiterCompanyPage and RecruiterJobsPage create/deactivate UI` | `frontend/src/dashboards/recruiter/RecruiterDashboard.jsx` |
| **F-25** | `frontend/recruiter-applicants-search-ui` | Build Applicants Pipeline shortlister & Consented Candidate Search | `feat(recruiter): add RecruiterApplicantsPage and RecruiterCandidateSearchPage` | `frontend/src/dashboards/recruiter/RecruiterDashboard.jsx` |
| **F-26** | `frontend/institution-analytics-ui` | Build Institution Placement Overview with skill & gap charts | `feat(institution): implement InstitutionOverview with cohort skill-gap charts` | `frontend/src/dashboards/institution/InstitutionDashboard.jsx` |
| **F-27** | `frontend/institution-student-directory` | Build Institution Student Directory & student registration form | `feat(institution): add InstitutionStudentsPage scoped to institution records` | `frontend/src/dashboards/institution/InstitutionDashboard.jsx` |
| **F-28** | `frontend/counselor-workspace-ui` | Build Career Counselor Assigned Students, Notes & Sessions workspace | `feat(counselor): implement CounselorOverview and CounselorWorkspacePage` | `frontend/src/dashboards/counselor/CounselorDashboard.jsx` |

### Part E: Market Analyst, Platform Admin & Super Admin Dashboards (5 PRs / 5 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **F-29** | `frontend/market-analyst-dashboard` | Build Market Analyst Overview, CSV Import & K-Means trigger UI | `feat(analyst): implement MarketAnalystOverview, DatasetManagementPage, and SkillTaxonomyManagePage` | `frontend/src/dashboards/analyst/MarketAnalystDashboard.jsx` |
| **F-30** | `frontend/platform-admin-moderation` | Build Platform Admin Operations, Employer Verification & Job Moderation | `feat(platform-admin): implement EmployerVerificationPage, JobModerationPage, and SupportRequestsPage` | `frontend/src/dashboards/admin/PlatformAdminDashboard.jsx` |
| **F-31** | `frontend/super-admin-overview-users` | Build Super Admin Command Center KPIs & User Management CRUD | `feat(super-admin): implement SuperAdminOverview and AdminUsersPage` | `frontend/src/dashboards/super_admin/SuperAdminDashboard.jsx` |
| **F-32** | `frontend/super-admin-rbac-institutions` | Build interactive 7-Role RBAC Matrix & Institution Management UI | `feat(super-admin): add RbacMatrixPage permission toggles and AdminInstitutionsPage` | `frontend/src/dashboards/super_admin/SuperAdminDashboard.jsx` |
| **F-33** | `frontend/super-admin-ml-config-audit` | Build ML Training/Confusion Matrix, System Config & Audit/Security UI | `feat(super-admin): add MLManagementPage, SystemConfigPage, and AuditAndSecurityPage` | `frontend/src/dashboards/super_admin/SuperAdminDashboard.jsx` |

### Part F: Routing Integration, Vitest Suite & Production Build (3 PRs / 4 Commits)

| PR # | Branch Name | PR Title | Commit Message(s) | Target Files / Scope |
|---|---|---|---|---|
| **F-34** | `frontend/app-router-wiring` | Wire all public and 7-role protected routes in App.jsx & main.jsx | `feat(router): connect all public and role-guarded routes in App.jsx and main.jsx` | `frontend/src/App.jsx`, `frontend/src/main.jsx` |
| **F-35** | `frontend/vitest-suite-setup` | Add Vitest + jsdom setup & public/auth/dashboard test cases | `test(frontend): add setup.js with ResizeObserver mock and App.test.jsx suite` | `frontend/src/test/setup.js`, `frontend/src/test/App.test.jsx` |
| **F-36** | `frontend/vitest-fixes-and-build-check` | Fix multi-element text queries & verify Vite production bundle | `test(frontend): handle header/footer link assertions cleanly in App.test.jsx`<br>`chore(build): verify zero-error Vite production bundle` | `frontend/src/test/App.test.jsx` |

---

## 5. Recommended Merge & Integration Order

To keep `main` green at every milestone, merge in 4 synchronized waves:

1. **Wave 1 (Foundation)**: `L-01` through `L-14` (Database models & migrations), `B-01` through `B-09` (Core config, Auth, RBAC, Audit), `F-01` through `F-05` (Vite setup, Axios, AuthContext, Layouts).
2. **Wave 2 (Core Engines & Public Portal)**: `L-15` through `L-31` (Resume parser, NLP extraction, ML classifier, Recommender, Clustering, Trends), `B-10` through `B-21` (Admin, Candidate, Resume, Recommendation, Learning, Job Search APIs), `F-06` through `F-13` (Public pages & Auth UI).
3. **Wave 3 (Role Workflows & Dashboards)**: `L-32` through `L-35` (Seed datasets & initial ML model), `B-22` through `B-31` (Moderation, Recruiter, Institution, Counselor, Market & ML APIs), `F-14` through `F-34` (All 7 role dashboards & App routing).
4. **Wave 4 (QA, Tests & Documentation)**: `L-36`, `B-32` through `B-36` (Backend test suite), `F-35` through `F-36` (Frontend Vitest suite & production build).
