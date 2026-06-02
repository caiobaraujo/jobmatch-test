from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from .forms import JobForm
from .models import Job


def company_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != User.UserType.COMPANY:
            messages.error(request, "Apenas empresas podem acessar essa página.")
            return redirect("dashboard")

        return view_func(request, *args, **kwargs)

    return wrapper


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

    return render(
        request,
        "jobs/job_detail.html",
        {
            "job": job,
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