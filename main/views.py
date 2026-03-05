from __future__ import annotations

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import FormView, RedirectView, View

from .forms import ProfileForm, RegisterForm
from .models import Profile, ProfileImage


class HomeRedirectView(RedirectView):
    pattern_name = "profile"

    def get_redirect_url(self, *args, **kwargs):
        if self.request.user.is_authenticated:
            return super().get_redirect_url(*args, **kwargs)
        return reverse_lazy("login")


class RegisterView(FormView):
    template_name = "register.html"
    form_class = RegisterForm
    success_url = reverse_lazy("profile")

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return super().form_valid(form)


class ProfileView(LoginRequiredMixin, View):
    template_name = "profile.html"
    login_url = reverse_lazy("login")

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        form = ProfileForm(instance=profile)
        return render(
            request,
            self.template_name,
            {"form": form, "profile": profile, "images": profile.images.order_by("-uploaded_at")},
        )

    def post(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        form = ProfileForm(request.POST, instance=profile)
        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {"form": form, "profile": profile, "images": profile.images.order_by("-uploaded_at")},
            )

        form.save()

        delete_ids = request.POST.getlist("delete_image")
        if delete_ids:
            ProfileImage.objects.filter(profile=profile, id__in=delete_ids).delete()

        for upload in request.FILES.getlist("example_pics"):
            filename = (upload.name or "").lower()
            if not filename.endswith((".jpg", ".jpeg", ".png", ".gif", ".webp")):
                messages.error(request, f"Unsupported file type: {upload.name}")
                continue
            ProfileImage.objects.create(profile=profile, image=upload)

        messages.success(request, "Your profile was saved.")
        return redirect("profile")
