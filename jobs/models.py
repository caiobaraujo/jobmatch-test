from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import CandidateProfile, User


class Job(models.Model):
    class SalaryRange(models.TextChoices):
        UP_TO_1000 = "UP_TO_1000", "Até 1.000"
        BETWEEN_1000_2000 = "BETWEEN_1000_2000", "De 1.000 a 2.000"
        BETWEEN_2000_3000 = "BETWEEN_2000_3000", "De 2.000 a 3.000"
        ABOVE_3000 = "ABOVE_3000", "Acima de 3.000"

    company = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="jobs",
        verbose_name="empresa",
    )
    title = models.CharField("nome da vaga", max_length=150)
    salary_range = models.CharField(
        "faixa salarial",
        max_length=30,
        choices=SalaryRange.choices,
    )
    requirements = models.TextField("requisitos")
    minimum_education = models.PositiveSmallIntegerField(
        "escolaridade mínima",
        choices=CandidateProfile.EducationLevel.choices,
    )

    created_at = models.DateTimeField("criada em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizada em", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "vaga"
        verbose_name_plural = "vagas"

    def __str__(self):
        return self.title

    def clean(self):
        if self.company_id and self.company.user_type != User.UserType.COMPANY:
            raise ValidationError("A vaga precisa estar vinculada a um usuário do tipo empresa.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def candidates_count(self):
        return self.applications.count()

    def is_salary_compatible(self, candidate_profile):
        salary = candidate_profile.salary_expectation

        if self.salary_range == self.SalaryRange.UP_TO_1000:
            return salary <= Decimal("1000.00")

        if self.salary_range == self.SalaryRange.BETWEEN_1000_2000:
            return Decimal("1000.00") <= salary <= Decimal("2000.00")

        if self.salary_range == self.SalaryRange.BETWEEN_2000_3000:
            return Decimal("2000.00") <= salary <= Decimal("3000.00")

        if self.salary_range == self.SalaryRange.ABOVE_3000:
            return salary > Decimal("3000.00")

        return False

    def is_education_compatible(self, candidate_profile):
        return candidate_profile.education_level >= self.minimum_education

    def calculate_candidate_score(self, candidate_profile):
        score = 0

        if self.is_salary_compatible(candidate_profile):
            score += 1

        if self.is_education_compatible(candidate_profile):
            score += 1

        return score


class Application(models.Model):
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="applications",
        verbose_name="vaga",
    )
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
        verbose_name="candidato",
    )
    created_at = models.DateTimeField("candidatura criada em", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "candidatura"
        verbose_name_plural = "candidaturas"
        constraints = [
            models.UniqueConstraint(
                fields=["job", "candidate"],
                name="unique_application_per_candidate_and_job",
            )
        ]

    def __str__(self):
        return f"{self.candidate.email} -> {self.job.title}"

    def clean(self):
        if self.candidate_id and self.candidate.user_type != User.UserType.CANDIDATE:
            raise ValidationError("A candidatura precisa estar vinculada a um usuário do tipo candidato.")

        if self.candidate_id and not hasattr(self.candidate, "candidate_profile"):
            raise ValidationError("O candidato precisa ter um perfil preenchido.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def score(self):
        return self.job.calculate_candidate_score(self.candidate.candidate_profile)
