from django import forms

from .models import Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = (
            "title",
            "salary_range",
            "requirements",
            "minimum_education",
        )
        widgets = {
            "requirements": forms.Textarea(attrs={"rows": 5}),
        }