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