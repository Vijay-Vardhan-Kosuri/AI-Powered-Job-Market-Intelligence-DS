"""Seed CareerScope with RBAC catalog, 105+ skills, 32 job roles, 54 jobs, demo accounts, resumes, market data, and trained ML models."""
import random
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import Notification, User, UserConsentRecord
from apps.candidates.models import CandidateSkill, StudentProfile
from apps.institutions.models import (
    CounselingSession,
    CounselorAssignment,
    CounselorNote,
    Institution,
)
from apps.jobs.models import (
    Job,
    JobApplication,
    JobPreferredSkill,
    JobRequiredSkill,
    JobRole,
    SavedJob,
)
from apps.learning.models import CandidateProgress, LearningResource
from apps.market_intelligence.models import (
    JobMarketDataset,
    SkillClusterSummary,
    SkillDemandRecord,
)
from apps.ml_management.models import MLModel, ModelTrainingHistory
from apps.permissions.models import ModuleToggle, Role, SystemConfiguration, UserRole
from apps.permissions.services import bootstrap_rbac_catalog
from apps.recommendations.services import generate_recommendations_for_candidate
from apps.recruiters.models import CompanyProfile, RecruiterProfile
from apps.resumes.models import Resume
from apps.resumes.services import analyze_resume_text_and_persist
from apps.skills.models import Skill, SkillCategory
from ml_engine.classification.classifier import train_resume_classifier
from ml_engine.clustering.clusterer import cluster_job_market_profiles


SKILL_TAXONOMY = {
    "Programming Languages": [
        ("Python", ["py", "python3"], 96),
        ("Java", ["java8", "java17", "jdk"], 88),
        ("JavaScript", ["js", "ecmascript", "es6"], 94),
        ("TypeScript", ["ts"], 86),
        ("C++", ["cpp"], 76),
        ("C#", ["csharp", "c-sharp"], 72),
        ("Go", ["golang"], 74),
        ("Rust", [], 62),
        ("R", ["r programming", "r language"], 68),
        ("SQL", ["structured query language", "tsql", "pl/sql"], 95),
        ("Scala", [], 58),
        ("Kotlin", [], 65),
        ("PHP", [], 55),
        ("Bash", ["shell scripting", "bash scripting"], 72),
    ],
    "Databases": [
        ("MySQL", ["mysql8"], 88),
        ("PostgreSQL", ["postgres"], 89),
        ("MongoDB", ["mongo"], 82),
        ("Redis", [], 78),
        ("Oracle Database", ["oracle sql"], 68),
        ("Snowflake", [], 81),
        ("BigQuery", ["google bigquery"], 76),
        ("Elasticsearch", ["elastic"], 70),
        ("SQLite", [], 60),
        ("DynamoDB", [], 68),
    ],
    "Data Analytics": [
        ("Microsoft Excel", ["excel", "advanced excel"], 90),
        ("Power BI", ["powerbi", "microsoft power bi"], 88),
        ("Tableau", [], 84),
        ("Exploratory Data Analysis", ["eda"], 80),
        ("Data Visualization", ["data viz"], 83),
        ("Google Analytics", ["ga4"], 66),
        ("Looker", ["looker studio"], 68),
        ("ETL Pipelines", ["etl", "elt"], 82),
        ("Apache Airflow", ["airflow"], 77),
        ("dbt", ["data build tool"], 74),
        ("A/B Testing", ["ab testing", "experimentation"], 75),
    ],
    "Data Science": [
        ("Pandas", [], 90),
        ("NumPy", [], 88),
        ("Statistics", ["statistical modeling", "hypothesis testing"], 87),
        ("Probability", [], 74),
        ("SciPy", [], 70),
        ("Time Series Forecasting", ["time series"], 76),
        ("Feature Engineering", [], 80),
        ("Data Wrangling", ["data cleaning"], 79),
        ("Jupyter", ["jupyter notebook"], 75),
        ("Apache Spark", ["pyspark", "spark"], 81),
    ],
    "Machine Learning": [
        ("Scikit-learn", ["sklearn"], 89),
        ("TensorFlow", ["tf"], 82),
        ("PyTorch", [], 86),
        ("Natural Language Processing", ["nlp"], 84),
        ("Computer Vision", ["cv", "opencv"], 75),
        ("Deep Learning", ["neural networks"], 83),
        ("XGBoost", [], 78),
        ("MLOps", ["mlops"], 81),
        ("Large Language Models", ["llms", "llm", "generative ai"], 91),
        ("Model Evaluation", ["cross validation"], 74),
        ("Hugging Face", ["transformers"], 79),
    ],
    "Web Development": [
        ("React", ["react.js", "reactjs"], 93),
        ("HTML5", ["html"], 85),
        ("CSS3", ["css"], 84),
        ("Tailwind CSS", ["tailwindcss"], 82),
        ("Node.js", ["nodejs"], 86),
        ("Express.js", ["express"], 77),
        ("Django", ["django rest framework", "drf"], 84),
        ("FastAPI", [], 83),
        ("Flask", [], 74),
        ("Next.js", ["nextjs"], 80),
        ("GraphQL", [], 72),
        ("REST APIs", ["rest api", "restful apis"], 92),
        ("Spring Boot", ["spring"], 79),
    ],
    "Cloud Computing": [
        ("AWS", ["amazon web services"], 93),
        ("Microsoft Azure", ["azure"], 84),
        ("Google Cloud Platform", ["gcp"], 80),
        ("Docker", [], 91),
        ("Kubernetes", ["k8s"], 87),
        ("Terraform", ["iac"], 82),
        ("CI/CD", ["github actions", "jenkins"], 88),
        ("Linux", ["ubuntu", "rhel"], 89),
        ("Serverless", ["aws lambda"], 73),
        ("Cloud Security", ["iam"], 78),
    ],
    "Software Development": [
        ("Git", ["github", "gitlab"], 95),
        ("Data Structures", ["dsa"], 88),
        ("Algorithms", [], 86),
        ("Object-Oriented Programming", ["oop"], 85),
        ("Microservices", [], 83),
        ("System Design", ["distributed systems"], 84),
        ("Unit Testing", ["pytest", "jest"], 82),
        ("Agile", ["scrum", "kanban"], 86),
        ("Design Patterns", [], 76),
        ("Cybersecurity Fundamentals", ["owasp", "appsec"], 79),
        ("SIEM", ["splunk", "qradar"], 74),
        ("Penetration Testing", ["vapt", "ethical hacking"], 72),
        ("Network Security", ["firewalls", "tcp/ip"], 76),
    ],
    "Business and Management": [
        ("Business Analysis", ["requirements gathering"], 81),
        ("Product Management", ["product roadmap"], 82),
        ("Stakeholder Management", [], 79),
        ("KPI Reporting", ["kpis", "metrics"], 77),
        ("Jira", ["confluence"], 80),
        ("Financial Modeling", [], 68),
        ("Market Research", [], 70),
        ("Project Management", ["pmp"], 78),
    ],
    "Communication and Soft Skills": [
        ("Communication", ["verbal communication", "written communication"], 92),
        ("Problem Solving", ["analytical thinking"], 91),
        ("Team Collaboration", ["teamwork"], 88),
        ("Presentation Skills", ["storytelling"], 82),
        ("Critical Thinking", [], 85),
        ("Leadership", ["mentoring"], 78),
        ("Time Management", [], 80),
    ],
}

JOB_ROLES_DATA = [
    ("Data Analyst", "Data & Analytics", 450000, 1050000, 0, 3, 92, "Data Analytics & BI Track", ["Python", "SQL", "Microsoft Excel", "Power BI", "Tableau", "Statistics", "Exploratory Data Analysis", "Data Visualization", "Communication"]),
    ("Data Scientist", "Data & Analytics", 800000, 1900000, 1, 4, 94, "Data Science & ML Track", ["Python", "SQL", "Pandas", "NumPy", "Statistics", "Scikit-learn", "Feature Engineering", "Machine Learning", "Data Visualization"]),
    ("Machine Learning Engineer", "AI & Machine Learning", 1000000, 2400000, 1, 5, 95, "Data Science & ML Track", ["Python", "Scikit-learn", "PyTorch", "TensorFlow", "Deep Learning", "MLOps", "Docker", "REST APIs", "Large Language Models"]),
    ("Software Developer", "Software Engineering", 600000, 1600000, 0, 3, 94, "Backend & Core Software Track", ["Python", "Java", "Data Structures", "Algorithms", "Object-Oriented Programming", "Git", "SQL", "REST APIs", "Unit Testing"]),
    ("Web Developer", "Web Engineering", 450000, 1300000, 0, 3, 90, "Full-Stack Web Track", ["JavaScript", "React", "HTML5", "CSS3", "Tailwind CSS", "Node.js", "REST APIs", "Git", "SQL"]),
    ("Business Analyst", "Business & Product", 500000, 1250000, 0, 3, 86, "Data Analytics & BI Track", ["SQL", "Microsoft Excel", "Power BI", "Business Analysis", "Stakeholder Management", "KPI Reporting", "Jira", "Communication"]),
    ("Cloud Engineer", "Cloud & DevOps", 850000, 2000000, 1, 4, 91, "Cloud & DevOps Track", ["AWS", "Linux", "Docker", "Kubernetes", "Terraform", "CI/CD", "Python", "Bash", "Cloud Security"]),
    ("Cybersecurity Analyst", "Cybersecurity", 650000, 1650000, 0, 4, 89, "Security & Infrastructure Track", ["Cybersecurity Fundamentals", "SIEM", "Network Security", "Linux", "Penetration Testing", "Cloud Security", "Python", "Communication"]),
    ("Full Stack Developer", "Web Engineering", 700000, 1800000, 1, 4, 93, "Full-Stack Web Track", ["React", "JavaScript", "TypeScript", "Node.js", "Django", "PostgreSQL", "REST APIs", "Docker", "Git"]),
    ("Backend Python Developer", "Software Engineering", 650000, 1650000, 1, 4, 88, "Backend & Core Software Track", ["Python", "Django", "FastAPI", "PostgreSQL", "Redis", "REST APIs", "Docker", "Unit Testing", "Git"]),
    ("Frontend React Developer", "Web Engineering", 550000, 1450000, 0, 3, 89, "Full-Stack Web Track", ["React", "JavaScript", "TypeScript", "HTML5", "CSS3", "Tailwind CSS", "Next.js", "REST APIs", "Git"]),
    ("Data Engineer", "Data & Analytics", 850000, 2100000, 1, 5, 91, "Data Engineering Track", ["Python", "SQL", "ETL Pipelines", "Apache Airflow", "Apache Spark", "Snowflake", "PostgreSQL", "AWS", "dbt"]),
    ("BI Developer", "Data & Analytics", 550000, 1300000, 1, 3, 80, "Data Analytics & BI Track", ["Power BI", "Tableau", "SQL", "Microsoft Excel", "Data Visualization", "Snowflake", "ETL Pipelines"]),
    ("AI Engineer", "AI & Machine Learning", 1100000, 2600000, 1, 5, 96, "Data Science & ML Track", ["Python", "Large Language Models", "Hugging Face", "PyTorch", "Natural Language Processing", "FastAPI", "Docker", "MLOps"]),
    ("NLP Engineer", "AI & Machine Learning", 950000, 2200000, 1, 4, 85, "Data Science & ML Track", ["Python", "Natural Language Processing", "Large Language Models", "Hugging Face", "PyTorch", "Scikit-learn", "FastAPI"]),
    ("DevOps Engineer", "Cloud & DevOps", 800000, 1950000, 1, 4, 90, "Cloud & DevOps Track", ["Docker", "Kubernetes", "CI/CD", "AWS", "Terraform", "Linux", "Bash", "Git", "Python"]),
    ("Site Reliability Engineer", "Cloud & DevOps", 950000, 2300000, 2, 5, 84, "Cloud & DevOps Track", ["Linux", "Kubernetes", "Docker", "AWS", "Python", "Go", "CI/CD", "System Design"]),
    ("Product Analyst", "Business & Product", 600000, 1400000, 0, 3, 82, "Data Analytics & BI Track", ["SQL", "A/B Testing", "Product Management", "Google Analytics", "Python", "Tableau", "KPI Reporting", "Communication"]),
    ("Product Manager", "Business & Product", 1100000, 2500000, 2, 6, 85, "Business & Product Track", ["Product Management", "Stakeholder Management", "Agile", "Jira", "Market Research", "KPI Reporting", "Communication", "SQL"]),
    ("QA Automation Engineer", "Software Engineering", 500000, 1250000, 0, 3, 79, "Backend & Core Software Track", ["Python", "Java", "Unit Testing", "CI/CD", "Git", "REST APIs", "Agile"]),
    ("Java Backend Developer", "Software Engineering", 700000, 1750000, 1, 4, 87, "Backend & Core Software Track", ["Java", "Spring Boot", "MySQL", "PostgreSQL", "Microservices", "REST APIs", "Docker", "Git"]),
    ("Database Administrator", "Data & Analytics", 600000, 1450000, 1, 4, 74, "Data Engineering Track", ["MySQL", "PostgreSQL", "Oracle Database", "SQL", "Linux", "ETL Pipelines", "Bash"]),
    ("Cloud Security Engineer", "Cybersecurity", 950000, 2200000, 2, 5, 86, "Security & Infrastructure Track", ["Cloud Security", "AWS", "Microsoft Azure", "Cybersecurity Fundamentals", "Kubernetes", "Terraform", "SIEM"]),
    ("SOC Analyst", "Cybersecurity", 500000, 1200000, 0, 2, 83, "Security & Infrastructure Track", ["SIEM", "Network Security", "Cybersecurity Fundamentals", "Linux", "Communication", "Problem Solving"]),
    ("Analytics Engineer", "Data & Analytics", 800000, 1850000, 1, 4, 84, "Data Engineering Track", ["SQL", "dbt", "Snowflake", "BigQuery", "Python", "ETL Pipelines", "Git"]),
    ("MLOps Engineer", "AI & Machine Learning", 1050000, 2400000, 2, 5, 87, "Cloud & DevOps Track", ["MLOps", "Docker", "Kubernetes", "AWS", "CI/CD", "Python", "PyTorch", "FastAPI"]),
    ("Computer Vision Engineer", "AI & Machine Learning", 950000, 2200000, 1, 4, 78, "Data Science & ML Track", ["Python", "Computer Vision", "PyTorch", "TensorFlow", "Deep Learning", "Docker", "C++"]),
    ("Mobile App Developer", "Software Engineering", 600000, 1550000, 0, 3, 77, "Full-Stack Web Track", ["Kotlin", "Java", "React", "TypeScript", "REST APIs", "Git", "SQLite"]),
    ("Research Scientist", "AI & Machine Learning", 1200000, 2800000, 2, 6, 76, "Data Science & ML Track", ["Python", "Deep Learning", "PyTorch", "Statistics", "Natural Language Processing", "Large Language Models"]),
    ("Solutions Architect", "Cloud & DevOps", 1400000, 3000000, 4, 8, 81, "Cloud & DevOps Track", ["AWS", "Microsoft Azure", "System Design", "Microservices", "Kubernetes", "Cloud Security", "Stakeholder Management"]),
    ("Technical Project Manager", "Business & Product", 950000, 2200000, 3, 7, 78, "Business & Product Track", ["Project Management", "Agile", "Jira", "Stakeholder Management", "Communication", "Leadership", "KPI Reporting"]),
    ("Junior Software Engineer", "Software Engineering", 450000, 950000, 0, 2, 91, "Backend & Core Software Track", ["Python", "JavaScript", "Data Structures", "Algorithms", "Git", "SQL", "REST APIs", "Problem Solving"]),
]

COMPANIES_DATA = [
    ("NexaPulse Analytics", "Data & AI Services", "500-1000", "Bengaluru"),
    ("CloudStrata Systems", "Cloud Infrastructure", "1000-5000", "Hyderabad"),
    ("FinLedger Technologies", "FinTech", "200-500", "Mumbai"),
    ("Vanguard CyberDefense", "Cybersecurity", "200-500", "Pune"),
    ("BrightCommerce Labs", "E-Commerce", "500-1000", "Bengaluru"),
    ("HealthMatrix Informatics", "HealthTech", "200-500", "Chennai"),
    ("AetherWorks Software", "Enterprise SaaS", "1000-5000", "Gurugram"),
    ("QuantGrid Insights", "Analytics Consulting", "50-200", "Noida"),
    ("VertexFlow Robotics", "AI & Automation", "200-500", "Pune"),
    ("CivicScale Digital", "Public Sector Tech", "200-500", "Delhi NCR"),
]

SAMPLE_RESUMES = {
    "candidate1@careerscope.demo": {
        "name": "Aarav Sharma",
        "headline": "Aspiring Data Analyst | Python, SQL & Business Intelligence",
        "degree": "B.Tech",
        "field": "Computer Science",
        "grad_year": 2026,
        "location": "Bengaluru",
        "exp": 0.5,
        "target_role": "Data Analyst",
        "resume_text": """Aarav Sharma
Bengaluru, India | B.Tech in Computer Science (2026)

EDUCATION
B.Tech in Computer Science and Engineering, National Institute of Technology Demo Campus (CGPA: 8.6/10)

EXPERIENCE
Data Analytics Intern at QuantGrid Insights (6 months)
- Built automated SQL queries on MySQL and PostgreSQL databases to clean customer cohorts.
- Performed Exploratory Data Analysis using Python, Pandas, and Microsoft Excel.
- Supported weekly KPI reporting dashboards for stakeholder reviews.

PROJECTS
Customer Churn EDA & Dashboard
- Analyzed 50,000 telecom records using Python, NumPy, Pandas, and Jupyter Notebook.
- Presented findings with clear Communication and Problem Solving documentation.

CERTIFICATIONS
Coursera Google Data Analytics Certificate
""",
    },
    "candidate2@careerscope.demo": {
        "name": "Priya Nair",
        "headline": "Full-Stack Developer | React, Django & PostgreSQL",
        "degree": "B.E.",
        "field": "Information Technology",
        "grad_year": 2025,
        "location": "Pune",
        "exp": 1.5,
        "target_role": "Full Stack Developer",
        "resume_text": """Priya Nair
Pune, India | Full-Stack Software Engineer (1.5 years experience)

EDUCATION
B.E. in Information Technology, Horizon School of Engineering (2025)

EXPERIENCE
Software Engineer at BrightCommerce Labs (1.5 years)
- Built responsive React, JavaScript, TypeScript, and Tailwind CSS interfaces.
- Designed REST APIs using Django, Python, PostgreSQL, and Redis caching.
- Containerized microservices with Docker and automated CI/CD pipelines using Git.

PROJECTS
E-Commerce Order Intelligence Portal
- Implemented JWT authentication, Unit Testing with Pytest, and Agile sprint tracking in Jira.

CERTIFICATIONS
AWS Certified Cloud Practitioner
""",
    },
    "candidate3@careerscope.demo": {
        "name": "Rohan Verma",
        "headline": "ML & NLP Enthusiast | Python, PyTorch & Scikit-learn",
        "degree": "M.Tech",
        "field": "Data Science & AI",
        "grad_year": 2026,
        "location": "Hyderabad",
        "exp": 1.0,
        "target_role": "Machine Learning Engineer",
        "resume_text": """Rohan Verma
Hyderabad, India | M.Tech Data Science & AI

EDUCATION
M.Tech in Data Science & Artificial Intelligence, National Institute of Technology Demo Campus

EXPERIENCE
Machine Learning Research Intern (1 year)
- Trained Natural Language Processing classification models with Scikit-learn, PyTorch, and Hugging Face.
- Built FastAPI inference endpoints deployed via Docker on AWS.
- Evaluated precision, recall, F1-score, and feature engineering pipelines using Pandas and NumPy.

PROJECTS
Document Classification & Large Language Models Assistant
- Benchmarked TF-IDF baselines against Transformer embeddings.
""",
    },
}


class Command(BaseCommand):
    help = "Seeds CareerScope database with realistic demonstration data and RBAC accounts."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Bootstrapping RBAC catalog...")
        bootstrap_rbac_catalog()

        # 1. Skill Categories & 105+ Skills
        self.stdout.write("Seeding skill categories and 100+ standardized skills...")
        skills_map = {}
        for order, (cat_name, skill_items) in enumerate(SKILL_TAXONOMY.items(), start=1):
            cat, _ = SkillCategory.objects.update_or_create(
                slug=slugify(cat_name),
                defaults={"name": cat_name, "display_order": order},
            )
            for s_name, aliases, demand in skill_items:
                sk, _ = Skill.objects.update_or_create(
                    slug=slugify(s_name),
                    defaults={
                        "name": s_name,
                        "category": cat,
                        "aliases_json": aliases,
                        "market_demand_score": float(demand),
                        "is_active": True,
                    },
                )
                skills_map[s_name] = sk

        # 2. Job Roles (32 roles)
        self.stdout.write("Seeding 32 standardized job roles...")
        roles_map = {}
        for title, cat, s_min, s_max, e_min, e_max, d_idx, cl_lbl, core_list in JOB_ROLES_DATA:
            jr, _ = JobRole.objects.update_or_create(
                slug=slugify(title),
                defaults={
                    "title": title,
                    "category": cat,
                    "description": f"Industry role focused on {title} responsibilities across {cat.lower()} teams.",
                    "avg_salary_min": s_min,
                    "avg_salary_max": s_max,
                    "experience_min": e_min,
                    "experience_max": e_max,
                    "demand_index": float(d_idx),
                    "cluster_label": cl_lbl,
                },
            )
            jr.core_skills.set([skills_map[sn] for sn in core_list if sn in skills_map])
            roles_map[title] = jr

        # 3. Learning Resources for core skills
        self.stdout.write("Seeding learning resources...")
        resource_templates = [
            ("beginner", "course", 14, "Foundations & Core Syntax", "Build a guided starter notebook or mini-app."),
            ("intermediate", "project", 18, "Applied Industry Workflows", "Complete an end-to-end portfolio project with real datasets."),
        ]
        for s_name, sk in list(skills_map.items())[:65]:
            for lvl, rtype, hrs, suffix, proj in resource_templates:
                LearningResource.objects.get_or_create(
                    skill=sk,
                    title=f"{s_name}: {suffix}",
                    defaults={
                        "provider": "CareerScope Open Curriculum",
                        "resource_type": rtype,
                        "difficulty_level": lvl,
                        "estimated_hours": hrs,
                        "url": f"https://learn.careerscope.example/paths/{sk.slug}/{lvl}",
                        "project_suggestion": f"{s_name} Practical Project: {proj}",
                        "description": f"Structured {lvl} track covering {s_name} concepts and hands-on practice.",
                    },
                )

        # 4. System Configurations & Module Toggles
        default_configs = [
            ("rec_weight_required_skill", "0.40", "float", "ml_recommendation", "Weight for required skill match"),
            ("rec_weight_preferred_skill", "0.20", "float", "ml_recommendation", "Weight for preferred skill match"),
            ("rec_weight_text_similarity", "0.20", "float", "ml_recommendation", "Weight for TF-IDF text cosine similarity"),
            ("rec_weight_experience", "0.10", "float", "ml_recommendation", "Weight for experience compatibility"),
            ("rec_weight_education", "0.10", "float", "ml_recommendation", "Weight for education compatibility"),
            ("max_resume_upload_mb", "5", "integer", "security", "Maximum resume upload size in MB"),
        ]
        for key, val, vtype, cat, desc in default_configs:
            SystemConfiguration.objects.get_or_create(
                key=key,
                defaults={"value": val, "value_type": vtype, "category": cat, "description": desc},
            )

        for m_key, m_name in [
            ("resume_parser", "Resume Upload & NLP Analysis"),
            ("job_recommendations", "Career Recommendation Engine"),
            ("market_intelligence", "Job Market Intelligence"),
            ("ml_training", "ML Model Training & Evaluation"),
            ("recruitment_portal", "Recruitment & Job Portal"),
        ]:
            ModuleToggle.objects.get_or_create(
                module_key=m_key, defaults={"module_name": m_name, "is_enabled": True}
            )

        # 5. Demo Users for all 7 RBAC roles
        self.stdout.write("Creating demo accounts for all 7 roles...")
        demo_accounts = [
            ("superadmin@careerscope.demo", "DevSuper@2026!", "Vikramaditya Rao", "super_admin", True),
            ("platformadmin@careerscope.demo", "DevPlatform@2026!", "Meera Krishnan", "platform_admin", False),
            ("institution@careerscope.demo", "DevInst@2026!", "Dr. Suresh Menon", "institution_admin", False),
            ("counselor@careerscope.demo", "DevCounselor@2026!", "Ananya Deshmukh", "career_counselor", False),
            ("recruiter@careerscope.demo", "DevRecruiter@2026!", "Kabir Malhotra", "recruiter", False),
            ("analyst@careerscope.demo", "DevAnalyst@2026!", "Neha Kulkarni", "market_analyst", False),
            ("candidate1@careerscope.demo", "DevStudent@2026!", "Aarav Sharma", "candidate", False),
            ("candidate2@careerscope.demo", "DevStudent@2026!", "Priya Nair", "candidate", False),
            ("candidate3@careerscope.demo", "DevStudent@2026!", "Rohan Verma", "candidate", False),
        ]
        users_by_email = {}
        for email, pwd, full_name, role_code, is_sa in demo_accounts:
            user = User.objects.filter(email=email).first()
            if not user:
                user = User.objects.create_user(
                    email=email,
                    password=pwd,
                    full_name=full_name,
                    primary_role_code=role_code,
                    is_active=True,
                    is_staff=role_code in ("super_admin", "platform_admin"),
                    is_superuser=is_sa,
                    is_protected_super_admin=is_sa,
                    email_verified=True,
                )
            role_obj = Role.objects.filter(code=role_code).first()
            if role_obj:
                UserRole.objects.get_or_create(user=user, role=role_obj)
            users_by_email[email] = user

        # 6. Institutions (2 institutions to verify isolation)
        inst1, _ = Institution.objects.update_or_create(
            code="NITDEMO",
            defaults={
                "name": "National Institute of Technology Demo Campus",
                "domain": "nitdemo.edu.in",
                "location": "Bengaluru",
                "contact_email": "placements@nitdemo.edu.in",
                "admin_user": users_by_email["institution@careerscope.demo"],
                "is_verified": True,
            },
        )
        inst2, _ = Institution.objects.update_or_create(
            code="HORIZONENG",
            defaults={
                "name": "Horizon School of Engineering",
                "domain": "horizon.edu.in",
                "location": "Pune",
                "contact_email": "career@horizon.edu.in",
                "is_verified": True,
            },
        )

        # 7. Companies & Recruiter Profiles
        companies = []
        for idx, (c_name, ind, size, hq) in enumerate(COMPANIES_DATA):
            comp, _ = CompanyProfile.objects.update_or_create(
                slug=slugify(c_name),
                defaults={
                    "name": c_name,
                    "industry": ind,
                    "company_size": size,
                    "headquarters_location": hq,
                    "website": f"https://{slugify(c_name)}.example.com",
                    "description": f"{c_name} is a demonstration employer partner in {ind}.",
                    "is_verified": True,
                    "verified_by": users_by_email["platformadmin@careerscope.demo"],
                },
            )
            companies.append(comp)

        recruiter_profile, _ = RecruiterProfile.objects.update_or_create(
            user=users_by_email["recruiter@careerscope.demo"],
            defaults={
                "company": companies[0],
                "job_title": "Lead Technical Recruiter",
                "department": "Talent Acquisition",
                "is_verified": True,
                "can_post_jobs": True,
            },
        )

        # 8. 54 Sample Job Postings across 10 companies & 32 roles
        self.stdout.write("Seeding 54 sample job postings...")
        locations = ["Bengaluru", "Hyderabad", "Pune", "Mumbai", "Chennai", "Gurugram", "Remote"]
        work_modes = ["hybrid", "onsite", "remote"]
        emp_types = ["full_time", "full_time", "full_time", "internship", "contract"]
        created_jobs = []
        if Job.objects.count() < 50:
            Job.objects.filter(is_sample_data=True).delete()
            rng = random.Random(42)
            roles_list = list(roles_map.values())
            for idx in range(54):
                role = roles_list[idx % len(roles_list)]
                comp = companies[idx % len(companies)]
                loc = locations[idx % len(locations)]
                wm = "remote" if loc == "Remote" else work_modes[idx % len(work_modes)]
                et = emp_types[idx % len(emp_types)]
                core = list(role.core_skills.all())
                req_subset = core[: max(3, min(5, len(core) - 1))]
                pref_subset = core[len(req_subset):]
                rec_owner = recruiter_profile if comp == companies[0] else None

                job = Job.objects.create(
                    title=f"{role.title}" if idx < len(roles_list) else f"{role.title} ({'Junior' if idx % 2 == 0 else 'Associate'})",
                    company=comp,
                    recruiter=rec_owner,
                    job_role=role,
                    category=role.category,
                    description=(
                        f"[Demonstration Sample Job] {comp.name} is seeking a motivated {role.title} "
                        f"in {loc} to collaborate across {role.category} initiatives, deliver scalable analytics "
                        f"and engineering solutions, and partner with cross-functional teams."
                    ),
                    requirements_text=f"Proficiency in {', '.join(s.name for s in req_subset)}.",
                    location=loc,
                    work_mode=wm,
                    employment_type=et,
                    experience_min=role.experience_min,
                    experience_max=role.experience_max,
                    education_requirement=role.typical_education,
                    salary_min=role.avg_salary_min,
                    salary_max=role.avg_salary_max,
                    status="approved",
                    is_active=True,
                    is_sample_data=True,
                )
                for s in req_subset:
                    JobRequiredSkill.objects.get_or_create(job=job, skill=s)
                for s in pref_subset:
                    JobPreferredSkill.objects.get_or_create(job=job, skill=s)
                created_jobs.append(job)
        else:
            created_jobs = list(Job.objects.all())

        # 9. Candidate Profiles, Resumes, Skills, Recommendations & Applications
        self.stdout.write("Seeding candidate profiles, synthetic resumes, and recommendations...")
        cand_profiles = []
        for idx, (c_email, c_data) in enumerate(SAMPLE_RESUMES.items()):
            c_user = users_by_email[c_email]
            inst = inst1 if idx in (0, 2) else inst2
            sp, _ = StudentProfile.objects.update_or_create(
                user=c_user,
                defaults={
                    "institution": inst,
                    "headline": c_data["headline"],
                    "bio": f"Synthetic demonstration candidate profile for {c_data['name']}.",
                    "location": c_data["location"],
                    "degree": c_data["degree"],
                    "field_of_study": c_data["field"],
                    "graduation_year": c_data["grad_year"],
                    "experience_years": c_data["exp"],
                    "target_role_name": c_data["target_role"],
                    "recruiter_search_consent": True,
                    "resume_public_consent": (idx == 0),
                },
            )
            UserConsentRecord.objects.update_or_create(
                user=c_user,
                consent_type="profile_search_visibility",
                defaults={"is_granted": True, "granted_at": timezone.now()},
            )
            if not Resume.objects.filter(candidate=c_user, is_active=True).exists():
                res = Resume.objects.create(
                    candidate=c_user,
                    original_filename=f"{slugify(c_data['name'])}_resume_demo.txt",
                    file_type="txt",
                    file_size_bytes=len(c_data["resume_text"]),
                    is_primary=True,
                    is_active=True,
                )
                analyze_resume_text_and_persist(res, c_data["resume_text"])
            generate_recommendations_for_candidate(c_user)
            cand_profiles.append(sp)

        # Counselor assignment & notes for candidate1 & candidate3
        counselor_user = users_by_email["counselor@careerscope.demo"]
        for c_email in ("candidate1@careerscope.demo", "candidate3@careerscope.demo"):
            c_user = users_by_email[c_email]
            CounselorAssignment.objects.get_or_create(
                counselor=counselor_user,
                student=c_user,
                defaults={"institution": inst1, "assigned_by": users_by_email["institution@careerscope.demo"]},
            )
            if not CounselorNote.objects.filter(counselor=counselor_user, student=c_user).exists():
                CounselorNote.objects.create(
                    counselor=counselor_user,
                    student=c_user,
                    note_type="skill_plan",
                    title="Initial Employability & Skill-Gap Review",
                    content="Strong foundational Python & SQL base. Recommend completing Power BI and Statistics projects.",
                    recommendations_json=["Power BI", "Statistics", "Data Visualization"],
                )
                CounselingSession.objects.create(
                    counselor=counselor_user,
                    student=c_user,
                    topic="Career Readiness & Portfolio Review",
                    scheduled_at=timezone.now() + timezone.timedelta(days=3),
                    status="scheduled",
                )

        # Sample applications & saved jobs
        if created_jobs and cand_profiles:
            for j in created_jobs[:3]:
                SavedJob.objects.get_or_create(candidate=cand_profiles[0], job=j)
            app_job = next((j for j in created_jobs if j.company == companies[0]), created_jobs[0])
            JobApplication.objects.get_or_create(
                job=app_job,
                candidate=cand_profiles[0],
                defaults={
                    "cover_note": "Excited to contribute Python, SQL, and analytics skills.",
                    "compatibility_score": 84.5,
                    "status": "shortlisted",
                },
            )
            JobApplication.objects.get_or_create(
                job=app_job,
                candidate=cand_profiles[1],
                defaults={
                    "cover_note": "Full-stack engineering background with React and Django.",
                    "compatibility_score": 76.0,
                    "status": "applied",
                },
            )

        # 10. Market Intelligence Dataset & 6-month Time-Series Demand Records
        self.stdout.write("Seeding market intelligence time-series dataset...")
        ds, _ = JobMarketDataset.objects.update_or_create(
            name="CareerScope Sample Job Market Demand Dataset (2026)",
            defaults={
                "source_label": "CareerScope Curated Demonstration Dataset (Synthetic Sample)",
                "period_label": "May 2026 - Oct 2026",
                "description": "Labeled sample dataset tracking monthly skill demand, industries, locations, and salary benchmarks.",
                "is_sample_data": True,
                "status": "active",
                "uploaded_by": users_by_email["analyst@careerscope.demo"],
                "cleaned_at": timezone.now(),
            },
        )
        if SkillDemandRecord.objects.filter(dataset=ds).count() == 0:
            months = ["2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"]
            tracked_skills = [
                ("Python", "Data Science", 180, 1150000, 14.5),
                ("SQL", "Data & Analytics", 165, 950000, 11.2),
                ("React", "Web Engineering", 145, 1050000, 12.8),
                ("AWS", "Cloud Infrastructure", 140, 1400000, 16.4),
                ("Large Language Models", "AI & Machine Learning", 95, 1750000, 34.0),
                ("Power BI", "Data & Analytics", 118, 850000, 13.5),
                ("Docker", "Cloud Infrastructure", 125, 1300000, 15.0),
                ("PyTorch", "AI & Machine Learning", 92, 1600000, 22.5),
                ("Django", "Web Engineering", 88, 1100000, 10.5),
                ("Cybersecurity Fundamentals", "Cybersecurity", 102, 1250000, 18.2),
                ("TypeScript", "Web Engineering", 110, 1180000, 17.6),
                ("Kubernetes", "Cloud Infrastructure", 96, 1550000, 19.4),
            ]
            loc_list = ["Bengaluru", "Hyderabad", "Pune", "Mumbai", "Gurugram"]
            for m_idx, month in enumerate(months):
                for s_idx, (sk_name, ind, base_cnt, sal, growth) in enumerate(tracked_skills):
                    sk_obj = skills_map.get(sk_name)
                    if not sk_obj:
                        continue
                    trend_factor = 1.0 + (m_idx * (growth / 100.0) * 0.22)
                    SkillDemandRecord.objects.create(
                        dataset=ds,
                        skill=sk_obj,
                        job_role=sk_name + " Specialist",
                        industry=ind,
                        location=loc_list[(m_idx + s_idx) % len(loc_list)],
                        period_month=month,
                        job_postings_count=int(round(base_cnt * trend_factor)),
                        demand_percentage=round(min(95.0, base_cnt / 2.2), 1),
                        avg_salary=sal,
                        growth_rate=growth,
                        is_sample_data=True,
                    )
            ds.record_count = SkillDemandRecord.objects.filter(dataset=ds).count()
            ds.save(update_fields=["record_count"])

        # 11. K-Means Clustering Summaries
        if SkillClusterSummary.objects.count() == 0:
            job_items = [
                {
                    "title": j.title,
                    "text": f"{j.category} {j.description}",
                    "skills": [rs.skill.name for rs in j.required_skills.all()],
                }
                for j in Job.objects.prefetch_related("required_skills__skill").all()
            ]
            clusters = cluster_job_market_profiles(job_items, n_clusters=5)
            for cl in clusters:
                SkillClusterSummary.objects.create(
                    dataset=ds,
                    cluster_id=cl["cluster_id"],
                    cluster_label=cl["cluster_label"],
                    top_skills_json=cl["top_skills"],
                    sample_roles_json=cl["sample_roles"],
                    size_count=cl["size_count"],
                    summary_text=cl["summary_text"],
                )

        # 12. Train & evaluate initial ML Resume Classifier on held-out split
        if MLModel.objects.count() == 0:
            self.stdout.write("Training & evaluating initial ML Resume Classifier on held-out split...")
            texts, labels = [], []
            for j in Job.objects.select_related("job_role").prefetch_related("required_skills__skill").all():
                lbl = j.category or (j.job_role.category if j.job_role else "Software Engineering")
                sk_txt = " ".join(rs.skill.name for rs in j.required_skills.all())
                texts.append(f"{j.title} {j.description} {j.requirements_text} {sk_txt}")
                labels.append(lbl)
            counts = {}
            for l in labels:
                counts[l] = counts.get(l, 0) + 1
            paired = [(t, l) for t, l in zip(texts, labels) if counts[l] >= 2]
            if len(paired) >= 10:
                f_texts, f_labels = zip(*paired)
                art_path = settings.ML_ARTIFACTS_DIR / "resume_classifier_v1.0.joblib"
                eval_res = train_resume_classifier(
                    list(f_texts), list(f_labels), algorithm="logistic_regression", test_size=0.25, artifact_path=art_path
                )
                mlm = MLModel.objects.create(
                    name="Resume Role Classifier",
                    model_type="resume_classifier",
                    version="v1.0",
                    algorithm="logistic_regression",
                    artifact_path=str(art_path),
                    status="active",
                    accuracy=eval_res["accuracy"],
                    precision_score=eval_res["precision"],
                    recall_score=eval_res["recall"],
                    f1_score=eval_res["f1_score"],
                    metrics_json={"classes": eval_res["classes"], "test_size": eval_res["test_size"]},
                    is_active=True,
                    trained_by=users_by_email["superadmin@careerscope.demo"],
                )
                ModelTrainingHistory.objects.create(
                    ml_model=mlm,
                    dataset=ds,
                    triggered_by=users_by_email["superadmin@careerscope.demo"],
                    parameters_json={"algorithm": "logistic_regression", "test_size": 0.25},
                    train_size=eval_res["train_size"],
                    test_size=eval_res["test_size"],
                    accuracy=eval_res["accuracy"],
                    precision_score=eval_res["precision"],
                    recall_score=eval_res["recall"],
                    f1_score=eval_res["f1_score"],
                    confusion_matrix_json=eval_res["confusion_matrix"],
                    status="completed",
                    notes="Initial held-out test evaluation during platform setup.",
                    completed_at=timezone.now(),
                )

        # Welcome notification for candidate1
        Notification.objects.get_or_create(
            user=users_by_email["candidate1@careerscope.demo"],
            title="Welcome to CareerScope",
            defaults={
                "message": "Your demonstration resume has been analyzed. Explore your career compatibility scores and skill-gap roadmap.",
                "notification_type": "recommendation",
                "link": "/dashboard/candidate/recommendations",
            },
        )

        self.stdout.write(self.style.SUCCESS("CareerScope database seeded successfully!"))
