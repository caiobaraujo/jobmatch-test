from django.urls import path

from . import views

urlpatterns = [
    path("minhas-vagas/", views.company_job_list, name="company_job_list"),
    path("minhas-vagas/nova/", views.job_create, name="job_create"),
    path("minhas-vagas/<int:pk>/", views.job_detail, name="job_detail"),
    path("minhas-vagas/<int:pk>/editar/", views.job_update, name="job_update"),
    path("minhas-vagas/<int:pk>/deletar/", views.job_delete, name="job_delete"),
]