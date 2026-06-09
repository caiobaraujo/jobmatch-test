from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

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


class CompanyJobCrudViewTests(TestCase):
    def setUp(self):
        self.company = User.objects.create_user(
            email="empresa@example.com",
            password="teste12345",
            user_type=User.UserType.COMPANY,
        )

        self.other_company = User.objects.create_user(
            email="outraempresa@example.com",
            password="teste12345",
            user_type=User.UserType.COMPANY,
        )

        self.candidate = User.objects.create_user(
            email="candidato@example.com",
            password="teste12345",
            user_type=User.UserType.CANDIDATE,
        )

        CandidateProfile.objects.create(
            user=self.candidate,
            salary_expectation=Decimal("2500.00"),
            experience="Experiência com atendimento.",
            education_level=CandidateProfile.EducationLevel.GRADUATION,
        )

    def test_company_can_access_job_list(self):
        self.client.login(
            email="empresa@example.com",
            password="teste12345",
        )

        response = self.client.get(reverse("company_job_list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "jobs/company_job_list.html")

    def test_candidate_cannot_access_company_job_list(self):
        self.client.login(
            email="candidato@example.com",
            password="teste12345",
        )

        response = self.client.get(reverse("company_job_list"))

        self.assertRedirects(response, reverse("dashboard"))

    def test_company_can_create_job_from_view(self):
        self.client.login(
            email="empresa@example.com",
            password="teste12345",
        )

        response = self.client.post(
            reverse("job_create"),
            {
                "title": "Assistente Administrativo",
                "salary_range": Job.SalaryRange.BETWEEN_1000_2000,
                "requirements": "Organização, atendimento e Excel.",
                "minimum_education": CandidateProfile.EducationLevel.HIGH_SCHOOL,
            },
        )

        self.assertRedirects(response, reverse("company_job_list"))
        self.assertTrue(
            Job.objects.filter(
                company=self.company,
                title="Assistente Administrativo",
            ).exists()
        )

    def test_company_can_update_own_job(self):
        job = Job.objects.create(
            company=self.company,
            title="Título antigo",
            salary_range=Job.SalaryRange.BETWEEN_1000_2000,
            requirements="Requisitos antigos.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        self.client.login(
            email="empresa@example.com",
            password="teste12345",
        )

        response = self.client.post(
            reverse("job_update", kwargs={"pk": job.pk}),
            {
                "title": "Título atualizado",
                "salary_range": Job.SalaryRange.BETWEEN_2000_3000,
                "requirements": "Requisitos atualizados.",
                "minimum_education": CandidateProfile.EducationLevel.GRADUATION,
            },
        )

        self.assertRedirects(response, reverse("job_detail", kwargs={"pk": job.pk}))

        job.refresh_from_db()

        self.assertEqual(job.title, "Título atualizado")
        self.assertEqual(job.salary_range, Job.SalaryRange.BETWEEN_2000_3000)

    def test_company_cannot_update_job_from_another_company(self):
        job = Job.objects.create(
            company=self.other_company,
            title="Vaga de outra empresa",
            salary_range=Job.SalaryRange.BETWEEN_1000_2000,
            requirements="Requisitos.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        self.client.login(
            email="empresa@example.com",
            password="teste12345",
        )

        response = self.client.get(
            reverse("job_update", kwargs={"pk": job.pk}),
        )

        self.assertEqual(response.status_code, 404)

    def test_company_can_delete_own_job(self):
        job = Job.objects.create(
            company=self.company,
            title="Vaga para deletar",
            salary_range=Job.SalaryRange.BETWEEN_1000_2000,
            requirements="Requisitos.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        self.client.login(
            email="empresa@example.com",
            password="teste12345",
        )

        response = self.client.post(
            reverse("job_delete", kwargs={"pk": job.pk}),
        )

        self.assertRedirects(response, reverse("company_job_list"))
        self.assertFalse(Job.objects.filter(pk=job.pk).exists())

class CandidateApplicationViewTests(TestCase):
    def setUp(self):
        self.company = User.objects.create_user(
            email="empresa2@example.com",
            password="teste12345",
            user_type=User.UserType.COMPANY,
        )

        self.candidate = User.objects.create_user(
            email="candidato2@example.com",
            password="teste12345",
            user_type=User.UserType.CANDIDATE,
        )

        CandidateProfile.objects.create(
            user=self.candidate,
            salary_expectation=Decimal("2500.00"),
            experience="Experiência administrativa.",
            education_level=CandidateProfile.EducationLevel.GRADUATION,
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Auxiliar Administrativo",
            salary_range=Job.SalaryRange.BETWEEN_2000_3000,
            requirements="Boa comunicação e organização.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

    def test_candidate_can_access_job_list(self):
        self.client.login(
            email="candidato2@example.com",
            password="teste12345",
        )

        response = self.client.get(reverse("job_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Auxiliar Administrativo")

    def test_candidate_can_apply_to_job(self):
        self.client.login(
            email="candidato2@example.com",
            password="teste12345",
        )

        response = self.client.post(
            reverse("apply_to_job", kwargs={"pk": self.job.pk})
        )

        self.assertRedirects(response, reverse("job_list"))
        self.assertTrue(
            Application.objects.filter(
                job=self.job,
                candidate=self.candidate,
            ).exists()
        )

    def test_company_cannot_apply_to_job(self):
        self.client.login(
            email="empresa2@example.com",
            password="teste12345",
        )

        response = self.client.post(
            reverse("apply_to_job", kwargs={"pk": self.job.pk})
        )

        self.assertRedirects(response, reverse("job_list"))
        self.assertFalse(
            Application.objects.filter(
                job=self.job,
                candidate=self.company,
            ).exists()
        )


class ReportsViewTests(TestCase):
    def setUp(self):
        self.company = User.objects.create_user(
            email="empresa-relatorio@example.com",
            password="teste12345",
            user_type=User.UserType.COMPANY,
        )

        self.candidate = User.objects.create_user(
            email="candidato-relatorio@example.com",
            password="teste12345",
            user_type=User.UserType.CANDIDATE,
        )

        CandidateProfile.objects.create(
            user=self.candidate,
            salary_expectation=Decimal("2500.00"),
            experience="Experiência em rotinas administrativas.",
            education_level=CandidateProfile.EducationLevel.GRADUATION,
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Analista de Relatórios",
            salary_range=Job.SalaryRange.BETWEEN_2000_3000,
            requirements="Conhecimento em análise de dados.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        Application.objects.create(
            job=self.job,
            candidate=self.candidate,
        )

    def test_company_can_access_reports(self):
        self.client.login(
            email="empresa-relatorio@example.com",
            password="teste12345",
        )

        response = self.client.get(reverse("reports"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "jobs/reports.html")
        self.assertContains(response, "Vagas criadas por mês")
        self.assertContains(response, "Candidatos recebidos por mês")

    def test_candidate_cannot_access_reports(self):
        self.client.login(
            email="candidato-relatorio@example.com",
            password="teste12345",
        )

        response = self.client.get(reverse("reports"))

        self.assertRedirects(response, reverse("dashboard"))


class ReportsViewTests(TestCase):
    def setUp(self):
        self.company = User.objects.create_user(
            email="empresa-relatorio@example.com",
            password="teste12345",
            user_type=User.UserType.COMPANY,
        )

        self.candidate = User.objects.create_user(
            email="candidato-relatorio@example.com",
            password="teste12345",
            user_type=User.UserType.CANDIDATE,
        )

        CandidateProfile.objects.create(
            user=self.candidate,
            salary_expectation=Decimal("2500.00"),
            experience="Experiência em rotinas administrativas.",
            education_level=CandidateProfile.EducationLevel.GRADUATION,
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Analista de Relatórios",
            salary_range=Job.SalaryRange.BETWEEN_2000_3000,
            requirements="Conhecimento em análise de dados.",
            minimum_education=CandidateProfile.EducationLevel.HIGH_SCHOOL,
        )

        Application.objects.create(
            job=self.job,
            candidate=self.candidate,
        )

    def test_company_can_access_reports(self):
        self.client.login(
            email="empresa-relatorio@example.com",
            password="teste12345",
        )

        response = self.client.get(reverse("reports"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "jobs/reports.html")
        self.assertContains(response, "Vagas criadas por mês")
        self.assertContains(response, "Candidatos recebidos por mês")

    def test_candidate_cannot_access_reports(self):
        self.client.login(
            email="candidato-relatorio@example.com",
            password="teste12345",
        )

        response = self.client.get(reverse("reports"))

        self.assertRedirects(response, reverse("dashboard"))
