from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("cadastro/empresa/", views.company_signup, name="company_signup"),
    path("cadastro/candidato/", views.candidate_signup, name="candidate_signup"),
]