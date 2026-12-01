# CareerScope Architecture & Technical Documentation

## 1. Modular Architecture
- **Frontend (`frontend/`)**: React + Vite + Tailwind CSS + Recharts + Lucide React + Axios + React Router.
- **Backend (`backend/`)**: Django 6 + Django REST Framework + SimpleJWT + PyMySQL across 14 domain apps (`accounts`, `permissions`, `audit`, `skills`, `institutions`, `candidates`, `recruiters`, `jobs`, `resumes`, `recommendations`, `learning`, `market_intelligence`, `ml_management`, `analytics`).
- **ML Engine (`ml_engine/`)**: Pure Python ML/NLP layer decoupled from Django views:
  - `preprocessing/`: text normalization and stopword filtering
  - `resume_parser/`: `pdfplumber` PDF & `python-docx` DOCX extraction + structured section parsing
  - `skill_extraction/`: boundary-aware regex + taxonomy alias matching
  - `classification/`: TF-IDF + LogisticRegression / RandomForest / MultinomialNB resume classifier with held-out split evaluation
  - `recommendation/`: explainable weighted scoring (configurable by Super Admin) + Jaccard/keyword fallback
  - `clustering/`: K-Means clustering on job descriptions with interpretable track summaries
  - `trend_analysis/`: Pandas/NumPy monthly demand series & emerging growth rates
  - `evaluation/`: precision, recall, F1, accuracy, and confusion matrix computation on held-out test sets

## 2. RBAC & Data Isolation
All authorization is enforced server-side via `HasCareerScopePermission`, `IsSuperAdminOnly`, and queryset isolation:
- **Super Admin**: Unrestricted access; `is_protected_super_admin` prevents modification/deactivation/deletion by lower admins.
- **Platform Admin**: Daily operations, employer verification, job moderation, support resolution; blocked from Super Admin modifications and protected system configs.
- **Institution Admin**: Scoped to `institution_id` of managed institution.
- **Career Counselor**: Scoped to active `CounselorAssignment` records.
- **Recruiter**: Scoped to own `CompanyProfile`; candidate search enforces `recruiter_search_consent=True`.
- **Market Intelligence Analyst**: Dataset import/cleaning, clustering, market analytics, ML evaluation visibility.
- **Student / Candidate**: Own profile, resumes, skills, consent preferences, recommendations, skill gaps, learning progress, and job applications.

## 3. Core Database Tables (MySQL)
`users`, `roles`, `permissions`, `role_permissions`, `user_roles`, `user_permissions`, `institutions`, `student_profiles`, `candidate_skills`, `recruiter_profiles`, `company_profiles`, `resumes`, `extracted_skills`, `skills`, `skill_categories`, `job_roles`, `jobs`, `job_required_skills`, `job_preferred_skills`, `resume_analysis`, `career_recommendations`, `skill_gap_analysis`, `learning_paths`, `learning_resources`, `candidate_progress`, `job_applications`, `saved_jobs`, `job_market_datasets`, `skill_demand_records`, `skill_cluster_summaries`, `ml_models`, `model_training_history`, `notifications`, `counselor_assignments`, `counselor_notes`, `counseling_sessions`, `audit_logs`, `user_consent_records`, `login_attempts`, `system_configurations`, `module_toggles`, `support_requests`, `job_reports`.
