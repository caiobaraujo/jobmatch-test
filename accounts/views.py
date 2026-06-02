from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import CandidateSignUpForm, CompanySignUpForm


def home(request):
    return render(request, "home.html")


def company_signup(request):
    if request.method == "POST":
        form = CompanySignUpForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Cadastro de empresa realizado com sucesso. Faça login.")
            return redirect("login")
    else:
        form = CompanySignUpForm()

    return render(
        request,
        "accounts/signup.html",
        {
            "form": form,
            "title": "Cadastro de empresa",
            "button_label": "Cadastrar empresa",
        },
    )


def candidate_signup(request):
    if request.method == "POST":
        form = CandidateSignUpForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Cadastro de candidato realizado com sucesso. Faça login.")
            return redirect("login")
    else:
        form = CandidateSignUpForm()

    return render(
        request,
        "accounts/signup.html",
        {
            "form": form,
            "title": "Cadastro de candidato",
            "button_label": "Cadastrar candidato",
        },
    )


@login_required
def dashboard(request):
    return render(request, "accounts/dashboard.html")