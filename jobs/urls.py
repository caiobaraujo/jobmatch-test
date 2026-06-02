from django.urls import path

from . import views

urlpatterns = [
    path("vagas/", views.job_list, name="job_list"),
    path("vagas/<int:pk>/candidatar/", views.apply_to_job, name="apply_to_job"),

    path("minhas-vagas/", views.company_job_list, name="company_job_list"),
    path("minhas-vagas/nova/", views.job_create, name="job_create"),
    path("minhas-vagas/<int:pk>/", views.job_detail, name="job_detail"),
    path("minhas-vagas/<int:pk>/editar/", views.job_update, name="job_update"),
    path("minhas-vagas/<int:pk>/deletar/", views.job_delete, name="job_delete"),

    path("relatorios/", views.reports, name="reports"),
]
