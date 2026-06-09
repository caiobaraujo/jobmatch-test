from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CandidateProfile, User


class CompanySignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email",)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = User.UserType.COMPANY

        if commit:
            user.save()

        return user


class CandidateSignUpForm(UserCreationForm):
    salary_expectation = forms.DecimalField(
        label="Pretensão salarial",
        max_digits=10,
        decimal_places=2,
        min_value=0,
    )
    experience = forms.CharField(
        label="Experiência",
        widget=forms.Textarea(attrs={"rows": 4}),
    )
    education_level = forms.TypedChoiceField(
        label="Última escolaridade",
        choices=CandidateProfile.EducationLevel.choices,
        coerce=int,
    )

    class Meta:
        model = User
        fields = ("email",)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = User.UserType.CANDIDATE

        if commit:
            user.save()

            CandidateProfile.objects.create(
                user=user,
                salary_expectation=self.cleaned_data["salary_expectation"],
                experience=self.cleaned_data["experience"],
                education_level=self.cleaned_data["education_level"],
            )

        return user
