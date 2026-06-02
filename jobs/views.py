import json
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from .forms import JobForm
from .models import Application, Job


def company_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != User.UserType.COMPANY:
            messages.error(request, "Apenas empresas podem acessar essa página.")
            return redirect("dashboard")

        return view_func(request, *args, **kwargs)

    return wrapper


@login_required
def job_list(request):
    jobs = Job.objects.select_related("company").prefetch_related("applications")

    already_applied_job_ids = []

    if request.user.user_type == User.UserType.CANDIDATE:
        already_applied_job_ids = list(
            request.user.applications.values_list("job_id", flat=True)
        )

    return render(
        request,
        "jobs/job_list.html",
        {
            "jobs": jobs,
            "already_applied_job_ids": already_applied_job_ids,
        },
    )


@login_required
def apply_to_job(request, pk):
    if request.user.user_type != User.UserType.CANDIDATE:
        messages.error(request, "Apenas candidatos podem se candidatar a vagas.")
        return redirect("job_list")

    job = get_object_or_404(Job, pk=pk)

    if request.method == "POST":
        application, created = Application.objects.get_or_create(
            job=job,
            candidate=request.user,
        )

        if created:
            messages.success(request, "Candidatura realizada com sucesso.")
        else:
            messages.info(request, "Você já se candidatou a esta vaga.")

        return redirect("job_list")

    return redirect("job_list")


@company_required
def company_job_list(request):
    jobs = request.user.jobs.all().prefetch_related("applications")

    return render(
        request,
        "jobs/company_job_list.html",
        {
            "jobs": jobs,
        },
    )


@company_required
def job_detail(request, pk):
    job = get_object_or_404(
        Job,
        pk=pk,
        company=request.user,
    )

    applications = job.applications.select_related(
        "candidate",
        "candidate__candidate_profile",
    )

    return render(
        request,
        "jobs/job_detail.html",
        {
            "job": job,
            "applications": applications,
        },
    )


@company_required
def job_create(request):
    if request.method == "POST":
        form = JobForm(request.POST)

        if form.is_valid():
            job = form.save(commit=False)
            job.company = request.user
            job.save()

            messages.success(request, "Vaga criada com sucesso.")
            return redirect("company_job_list")
    else:
        form = JobForm()

    return render(
        request,
        "jobs/job_form.html",
        {
            "form": form,
            "title": "Criar vaga",
            "button_label": "Criar vaga",
        },
    )


@company_required
def job_update(request, pk):
    job = get_object_or_404(
        Job,
        pk=pk,
        company=request.user,
    )

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)

        if form.is_valid():
            form.save()

            messages.success(request, "Vaga atualizada com sucesso.")
            return redirect("job_detail", pk=job.pk)
    else:
        form = JobForm(instance=job)

    return render(
        request,
        "jobs/job_form.html",
        {
            "form": form,
            "title": "Editar vaga",
            "button_label": "Salvar alterações",
        },
    )


@company_required
def job_delete(request, pk):
    job = get_object_or_404(
        Job,
        pk=pk,
        company=request.user,
    )

    if request.method == "POST":
        job.delete()

        messages.success(request, "Vaga deletada com sucesso.")
        return redirect("company_job_list")

    return render(
        request,
        "jobs/job_confirm_delete.html",
        {
            "job": job,
        },
    )


@company_required
def reports(request):
    jobs_by_month = (
        Job.objects.filter(company=request.user)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )

    applications_by_month = (
        Application.objects.filter(job__company=request.user)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )

    job_labels = []
    job_data = []

    for item in jobs_by_month:
        job_labels.append(item["month"].strftime("%m/%Y"))
        job_data.append(item["total"])

    application_labels = []
    application_data = []

    for item in applications_by_month:
        application_labels.append(item["month"].strftime("%m/%Y"))
        application_data.append(item["total"])

    return render(
        request,
        "jobs/reports.html",
        {
            "job_labels_json": json.dumps(job_labels),
            "job_data_json": json.dumps(job_data),
            "application_labels_json": json.dumps(application_labels),
            "application_data_json": json.dumps(application_data),
        },
    )
