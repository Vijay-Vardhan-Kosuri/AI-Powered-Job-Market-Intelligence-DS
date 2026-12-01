# CareerScope – AI-Powered Job Market Intelligence & Career Recommendation Platform

CareerScope is a full-stack, database-driven job market intelligence, resume analytics, skill-gap analysis, and recruitment platform built with **React + Vite + Tailwind CSS + Recharts**, **Django + Django REST Framework + JWT**, **MySQL**, and **scikit-learn / Pandas / NumPy / pdfplumber / python-docx**.

---

## Project Structure

```text
CareerScope/
├── frontend/               # React + Vite + Tailwind CSS + Recharts + Lucide React
├── backend/                # Django + DRF + PyMySQL + 14 modular apps
├── ml_engine/              # Standalone NLP, Resume Parser, Recommender, Classifier, Clustering
├── datasets/               # Sample CSV datasets for Market Intelligence imports
├── documentation/          # Technical architecture & schema documentation
├── scripts/                # MySQL initialization SQL scripts
├── .env.example            # Environment configuration template
└── README.md
```

---

## Local Setup & MySQL Configuration

### 1. Initialize MySQL Database
Ensure MySQL 8.0 is running on `127.0.0.1:3306`, then create the database:
```sql
SOURCE scripts/setup_mysql.sql;
```
Copy `.env.example` to `.env` in `CareerScope/` and set your MySQL credentials (`DB_NAME=careerscope_db`, `DB_USER`, `DB_PASSWORD`).

### 2. Backend Setup, Migrations & Seed Data
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_careerscope
python manage.py runserver 8000
```

### 3. Frontend Setup
> **Windows PowerShell Note:** If PowerShell script execution is restricted on your system, use `npm.cmd` instead of `npm` (or run in Command Prompt `cmd`).

```bash
cd frontend
npm.cmd install
npm.cmd run dev
```
Open `http://localhost:5173` in your browser.

### Application URLs (Local)
- **Web Application (Frontend)**: `http://localhost:5173`
- **Backend REST API**: `http://127.0.0.1:8000/api/v1/`
- **Django Admin**: `http://127.0.0.1:8000/django-admin/`

---

## Demo Accounts (Development Only)

> **Security Notice:** These credentials are strictly for local RBAC testing and demonstration. Change all passwords immediately before any staging or production deployment.

| Role | Email | Development Password |
|---|---|---|
| **Super Admin** | `superadmin@careerscope.demo` | `DevSuper@2026!` |
| **Platform Admin** | `platformadmin@careerscope.demo` | `DevPlatform@2026!` |
| **Institution Admin** | `institution@careerscope.demo` | `DevInst@2026!` |
| **Career Counselor** | `counselor@careerscope.demo` | `DevCounselor@2026!` |
| **Recruiter / Employer** | `recruiter@careerscope.demo` | `DevRecruiter@2026!` |
| **Market Intelligence Analyst** | `analyst@careerscope.demo` | `DevAnalyst@2026!` |
| **Student / Candidate** | `candidate1@careerscope.demo` | `DevStudent@2026!` |

---

## Running Tests

### Backend Tests (Auth, RBAC, Isolation, Resume Parsing, ML, Workflows)
```bash
cd backend
python manage.py test tests -v 2
```

### Frontend Tests & Production Build
```bash
cd frontend
npm test
npm run build
```
