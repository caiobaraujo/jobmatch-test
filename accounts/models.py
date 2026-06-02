from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import UserManager


class User(AbstractUser):
    class UserType(models.TextChoices):
        COMPANY = "COMPANY", "Empresa"
        CANDIDATE = "CANDIDATE", "Candidato"

    username = None
    email = models.EmailField("email", unique=True)
    user_type = models.CharField(
        "tipo de usuário",
        max_length=20,
        choices=UserType.choices,
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["user_type"]

    objects = UserManager()

    def __str__(self):
        return self.email


class CandidateProfile(models.Model):
    class EducationLevel(models.IntegerChoices):
        ELEMENTARY = 1, "Ensino fundamental"
        HIGH_SCHOOL = 2, "Ensino médio"
        TECHNOLOGIST = 3, "Tecnólogo"
        GRADUATION = 4, "Ensino Superior"
        POSTGRADUATE = 5, "Pós / MBA / Mestrado"
        DOCTORATE = 6, "Doutorado"

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="candidate_profile",
    )
    salary_expectation = models.DecimalField(
        "pretensão salarial",
        max_digits=10,
        decimal_places=2,
    )
    experience = models.TextField("experiência")
    education_level = models.PositiveSmallIntegerField(
        "última escolaridade",
        choices=EducationLevel.choices,
    )

    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    def __str__(self):
        return f"Perfil de {self.user.email}"