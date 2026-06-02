from decimal import Decimal

from django.test import TestCase

from accounts.models import CandidateProfile, User
from jobs.models import Application, Job


class JobApplicationModelTests(TestCase):
    def setUp(self):
        self.company = User.objects.create_user(
            email="empresa@example.com",
            password="teste12345",
            user_type=User.UserType.COMPANY,
        )

        self.candidate = User.objects.create_user(
            email="candidato@example.com",
            password="teste12345",
            user_type=User.UserType.CANDIDATE,
        )

        self.candidate_profile = CandidateProfile.objects.create(
            user=self.candidate,
            salary_expectation=Decimal("2500.00"),
            experience="Experiência com atendimento e rotinas administrativas.",
            education_level=CandidateProfile.EducationLevel.GRADUATION,
        )

    def test_company_can_create_job(self):
        job = Job.objects.create(
            company=self.company,
            title="Analista Administrativo",
            salary_range=Job.SalaryRange.BETWEEN_2000_3000,
            requirements="Conhecimento em Excel e atendimento ao público.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        self.assertEqual(job.company, self.company)
        self.assertEqual(job.title, "Analista Administrativo")

    def test_candidate_can_apply_to_job(self):
        job = Job.objects.create(
            company=self.company,
            title="Analista Administrativo",
            salary_range=Job.SalaryRange.BETWEEN_2000_3000,
            requirements="Conhecimento em Excel e atendimento ao público.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        application = Application.objects.create(
            job=job,
            candidate=self.candidate,
        )

        self.assertEqual(application.job, job)
        self.assertEqual(application.candidate, self.candidate)

    def test_job_counts_candidates(self):
        job = Job.objects.create(
            company=self.company,
            title="Analista Administrativo",
            salary_range=Job.SalaryRange.BETWEEN_2000_3000,
            requirements="Conhecimento em Excel e atendimento ao público.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        Application.objects.create(
            job=job,
            candidate=self.candidate,
        )

        self.assertEqual(job.candidates_count, 1)

    def test_candidate_score_adds_salary_and_education_points(self):
        job = Job.objects.create(
            company=self.company,
            title="Analista Administrativo",
            salary_range=Job.SalaryRange.BETWEEN_2000_3000,
            requirements="Conhecimento em Excel e atendimento ao público.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        application = Application.objects.create(
            job=job,
            candidate=self.candidate,
        )

        self.assertEqual(application.score, 2)