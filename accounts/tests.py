from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .forms import CandidateSignUpForm, CompanySignUpForm
from .models import CandidateProfile, User


class SignUpFormTests(TestCase):
    def test_company_signup_form_creates_company_user(self):
        form = CompanySignUpForm(
            data={
                "email": "empresa-teste@example.com",
                "password1": "SenhaForte123",
                "password2": "SenhaForte123",
            }
        )

        self.assertTrue(form.is_valid())

        user = form.save()

        self.assertEqual(user.email, "empresa-teste@example.com")
        self.assertEqual(user.user_type, User.UserType.COMPANY)
        self.assertTrue(user.check_password("SenhaForte123"))

    def test_candidate_signup_form_creates_candidate_user_and_profile(self):
        form = CandidateSignUpForm(
            data={
                "email": "candidato-teste@example.com",
                "password1": "SenhaForte123",
                "password2": "SenhaForte123",
                "salary_expectation": Decimal("2500.00"),
                "experience": "Experiência com atendimento e rotinas administrativas.",
                "education_level": CandidateProfile.EducationLevel.GRADUATION,
            }
        )

        self.assertTrue(form.is_valid())

        user = form.save()

        self.assertEqual(user.email, "candidato-teste@example.com")
        self.assertEqual(user.user_type, User.UserType.CANDIDATE)
        self.assertTrue(hasattr(user, "candidate_profile"))
        self.assertEqual(
            user.candidate_profile.education_level,
            CandidateProfile.EducationLevel.GRADUATION,
        )


class AuthPageTests(TestCase):
    def test_login_page_loads_successfully(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Entrar")
