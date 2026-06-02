from django.contrib import admin

from .models import Application, Job


class ApplicationInline(admin.TabularInline):
    model = Application
    extra = 0
    readonly_fields = ("candidate", "created_at", "score")
    can_delete = False

    def score(self, obj):
        return obj.score


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company",
        "salary_range",
        "minimum_education",
        "candidates_count",
        "created_at",
    )
    list_filter = ("salary_range", "minimum_education", "created_at")
    search_fields = ("title", "company__email", "requirements")
    inlines = [ApplicationInline]

    def candidates_count(self, obj):
        return obj.candidates_count

    candidates_count.short_description = "nº de candidatos"


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("job", "candidate", "score", "created_at")
    list_filter = ("created_at",)
    search_fields = ("job__title", "candidate__email")

    def score(self, obj):
        return obj.score