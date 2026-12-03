from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import AccountForm, ProfileForm, RegistrationForm
from .models import Profile


def register(request):
    if request.user.is_authenticated:
        return redirect("users:dashboard")

    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            Profile.objects.create(user=user)
        login(request, user)
        messages.success(request, "Your account is ready. Welcome to Expense Tracker!")
        return redirect("users:dashboard")

    return render(request, "users/register.html", {"form": form})


@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "users/dashboard.html", {"profile": profile})


@login_required
def profile(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "users/profile.html", {"profile": user_profile})


@login_required
@transaction.atomic
def profile_edit(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)
    form_data = request.POST if request.method == "POST" else None
    account_form = AccountForm(form_data, instance=request.user)
    profile_form = ProfileForm(form_data, instance=user_profile)

    if request.method == "POST" and account_form.is_valid() and profile_form.is_valid():
        account_form.save()
        profile_form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("users:profile")

    return render(
        request,
        "users/profile_edit.html",
        {"account_form": account_form, "profile_form": profile_form},
    )