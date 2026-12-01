"""Comprehensive backend test suite: Auth, RBAC, Data Isolation, Resume Parsing, ML, and Workflows."""
import io
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from docx import Document
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import User
from apps.candidates.models import CandidateSkill, StudentProfile
from apps.jobs.models import Job
from apps.recruiters.models import CompanyProfile


class CareerScopeBackendTestSuite(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_careerscope")

    def _auth_client(self, email, password):
        client = APIClient()
        resp = client.post(
            "/api/v1/auth/login/", {"email": email, "password": password}, format="json"
        )
        self.assertEqual(resp.status_code, 200, resp.data)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
        return client, resp.data

    def test_authentication_and_deactivation(self):
        client = APIClient()
        reg = client.post(
            "/api/v1/auth/register/",
            {
                "email": "newgrad@test.demo",
                "password": "StrongPassword@123",
                "full_name": "New Graduate",
                "role": "candidate",
            },
            format="json",
        )
        self.assertEqual(reg.status_code, 201)
        self.assertIn("access", reg.data)

        user = User.objects.get(email="newgrad@test.demo")
        user.is_active = False
        user.save()
        login_resp = client.post(
            "/api/v1/auth/login/",
            {"email": "newgrad@test.demo", "password": "StrongPassword@123"},
            format="json",
        )
        self.assertEqual(login_resp.status_code, 400)

    def test_rbac_super_admin_protection_and_boundaries(self):
        sa_user = User.objects.get(email="superadmin@careerscope.demo")
        pa_client, _ = self._auth_client("platformadmin@careerscope.demo", "DevPlatform@2026!")

        patch_resp = pa_client.patch(
            f"/api/v1/admin/users/{sa_user.id}/",
            {"is_active": False},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 403)

        cfg_resp = pa_client.get("/api/v1/admin/config/")
        self.assertEqual(cfg_resp.status_code, 403)

        cand_client, _ = self._auth_client("candidate1@careerscope.demo", "DevStudent@2026!")
        self.assertEqual(cand_client.get("/api/v1/admin/users/").status_code, 403)
        self.assertEqual(
            cand_client.post(
                "/api/v1/ml/models/", {"algorithm": "logistic_regression"}, format="json"
            ).status_code,
            403,
        )

        sa_client, _ = self._auth_client("superadmin@careerscope.demo", "DevSuper@2026!")
        self.assertEqual(sa_client.get("/api/v1/admin/users/").status_code, 200)
        self.assertEqual(sa_client.get("/api/v1/admin/config/").status_code, 200)
        self.assertEqual(sa_client.get("/api/v1/admin/audit-logs/").status_code, 200)

    def test_institution_and_counselor_data_isolation(self):
        inst_client, _ = self._auth_client("institution@careerscope.demo", "DevInst@2026!")
        resp = inst_client.get("/api/v1/institution/students/")
        self.assertEqual(resp.status_code, 200)
        emails = {row["email"] for row in resp.data}
        self.assertIn("candidate1@careerscope.demo", emails)
        self.assertNotIn("candidate2@careerscope.demo", emails)

        counselor_client, _ = self._auth_client("counselor@careerscope.demo", "DevCounselor@2026!")
        cand2 = User.objects.get(email="candidate2@careerscope.demo")
        unassigned_resp = counselor_client.get(
            f"/api/v1/counselor/workspace/?student_id={cand2.id}"
        )
        self.assertEqual(unassigned_resp.status_code, 403)

    def test_recruiter_isolation_and_consent_enforcement(self):
        rec_client, _ = self._auth_client("recruiter@careerscope.demo", "DevRecruiter@2026!")

        other_comp = CompanyProfile.objects.create(
            name="Other Corp", slug="other-corp", is_verified=True
        )
        other_job = Job.objects.create(
            title="Secret Role",
            company=other_comp,
            category="Data & Analytics",
            description="Confidential",
            location="Mumbai",
            status="approved",
            is_active=True,
        )
        patch_other = rec_client.patch(
            f"/api/v1/recruiter/jobs/{other_job.id}/",
            {"title": "Hacked"},
            format="json",
        )
        self.assertEqual(patch_other.status_code, 403)

        sp2 = StudentProfile.objects.get(user__email="candidate2@careerscope.demo")
        sp2.recruiter_search_consent = False
        sp2.save()
        search_resp = rec_client.get("/api/v1/recruiter/candidates/")
        self.assertEqual(search_resp.status_code, 200)
        returned_ids = {c["candidate_id"] for c in search_resp.data}
        self.assertNotIn(sp2.user_id, returned_ids)

    def test_docx_resume_upload_extraction_and_recommendations(self):
        cand_client, _ = self._auth_client("candidate1@careerscope.demo", "DevStudent@2026!")

        doc = Document()
        doc.add_paragraph("EDUCATION")
        doc.add_paragraph("B.Tech Computer Science")
        doc.add_paragraph("EXPERIENCE")
        doc.add_paragraph(
            "2 years building Python, SQL, Power BI, Tableau, and Statistics pipelines."
        )
        doc.add_paragraph("CERTIFICATIONS")
        doc.add_paragraph("AWS Certified Cloud Practitioner")
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)

        upload = SimpleUploadedFile(
            "aarav_cv.docx",
            buf.read(),
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        up_resp = cand_client.post("/api/v1/resumes/", {"file": upload}, format="multipart")
        self.assertEqual(up_resp.status_code, 201, up_resp.data)
        self.assertGreaterEqual(up_resp.data["total_skills_found"], 4)
        extracted_names = {s["name"] for s in up_resp.data["extracted_skills"]}
        self.assertIn("Python", extracted_names)
        self.assertIn("Power BI", extracted_names)

        cs = CandidateSkill.objects.filter(
            candidate__user__email="candidate1@careerscope.demo",
            skill__name="Power BI",
            source="extracted",
        ).first()
        self.assertIsNotNone(cs)
        self.assertIsNone(cs.proficiency_level)

        recs_resp = cand_client.get("/api/v1/recommendations/")
        self.assertEqual(recs_resp.status_code, 200)
        self.assertGreater(len(recs_resp.data), 0)
        self.assertIn("breakdown", recs_resp.data[0])
        self.assertIn("disclaimer", recs_resp.data[0]["explanation"])

        gap_resp = cand_client.get("/api/v1/skill-gap/")
        self.assertEqual(gap_resp.status_code, 200)
        self.assertIn("existing_skills", gap_resp.data)
        self.assertIn("missing_required_skills", gap_resp.data)

    def test_end_to_end_job_apply_and_recruiter_shortlist(self):
        rec_client, _ = self._auth_client("recruiter@careerscope.demo", "DevRecruiter@2026!")
        create_job = rec_client.post(
            "/api/v1/recruiter/jobs/",
            {
                "title": "Junior BI Analyst",
                "category": "Data & Analytics",
                "description": "Analyze metrics using SQL, Python, and Power BI.",
                "location": "Bengaluru",
                "work_mode": "hybrid",
                "employment_type": "full_time",
                "required_skills": ["Python", "SQL", "Power BI"],
                "preferred_skills": ["Communication"],
            },
            format="json",
        )
        self.assertEqual(create_job.status_code, 201)
        job_id = create_job.data["id"]

        cand_client, _ = self._auth_client("candidate1@careerscope.demo", "DevStudent@2026!")
        apply_resp = cand_client.post(
            f"/api/v1/jobs/{job_id}/apply/",
            {"cover_note": "Ready to join."},
            format="json",
        )
        self.assertEqual(apply_resp.status_code, 201)
        app_id = apply_resp.data["id"]

        shortlist_resp = rec_client.patch(
            f"/api/v1/recruiter/applicants/{app_id}/",
            {"status": "shortlisted", "recruiter_notes": "Strong analytics match"},
            format="json",
        )
        self.assertEqual(shortlist_resp.status_code, 200)
        self.assertEqual(shortlist_resp.data["status"], "shortlisted")

    def test_ml_model_training_and_market_intelligence(self):
        sa_client, _ = self._auth_client("superadmin@careerscope.demo", "DevSuper@2026!")
        train_resp = sa_client.post(
            "/api/v1/ml/models/",
            {"algorithm": "multinomial_nb", "test_size": 0.25},
            format="json",
        )
        self.assertEqual(train_resp.status_code, 201, train_resp.data)
        self.assertIn("accuracy", train_resp.data)
        self.assertIn("confusion_matrix", train_resp.data)

        mkt_resp = sa_client.get("/api/v1/public/market-intelligence/")
        self.assertEqual(mkt_resp.status_code, 200)
        self.assertGreater(len(mkt_resp.data["top_skills"]), 0)
        self.assertGreater(len(mkt_resp.data["clusters"]), 0)
