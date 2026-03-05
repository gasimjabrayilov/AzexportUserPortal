from __future__ import annotations

from typing import List

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"autocomplete": "username", "autocapitalize": "none", "spellcheck": "false"}
        )
        self.fields["email"].widget.attrs.update({"autocomplete": "email"})
        self.fields["password1"].widget.attrs.update(
            {"autocomplete": "new-password", "autocapitalize": "none", "spellcheck": "false"}
        )
        self.fields["password2"].widget.attrs.update(
            {"autocomplete": "new-password", "autocapitalize": "none", "spellcheck": "false"}
        )

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")
        if password1 and password2:
            if password1 != password1.strip():
                self.add_error("password1", "Password cannot start or end with spaces.")
            if password2 != password2.strip():
                self.add_error("password2", "Password cannot start or end with spaces.")
            if password1 != password2 and password1.strip() == password2.strip():
                self.add_error("password2", "Passwords do not match (check for leading/trailing spaces).")
        return cleaned


class LoginForm(AuthenticationForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"autocomplete": "username", "autocapitalize": "none", "spellcheck": "false"}
        )
        self.fields["password"].widget.attrs.update(
            {"autocomplete": "current-password", "autocapitalize": "none", "spellcheck": "false"}
        )


class ProfileForm(forms.ModelForm):
    keywords_text = forms.CharField(
        required=False,
        max_length=2000,
        help_text="Comma-separated keywords (e.g., logistics, packaging, export).",
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
        label="Keywords",
    )

    class Meta:
        model = Profile
        fields = (
            "full_name",
            "position",
            "company_name",
            "company_address",
            "phone",
            "services_text",
            "website",
        )
        widgets = {
            "services_text": forms.Textarea(attrs={"rows": 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and isinstance(self.instance.keywords, list):
            self.fields["keywords_text"].initial = ", ".join(self.instance.keywords)

    def clean_keywords_text(self) -> List[str]:
        raw = (self.cleaned_data.get("keywords_text") or "").strip()
        if not raw:
            return []
        keywords: List[str] = []
        for item in raw.split(","):
            keyword = item.strip()
            if not keyword:
                continue
            keywords.append(keyword)
        # De-duplicate while preserving order.
        deduped: List[str] = []
        seen = set()
        for keyword in keywords:
            lowered = keyword.lower()
            if lowered in seen:
                continue
            seen.add(lowered)
            deduped.append(keyword)
        return deduped[:50]

    def save(self, commit=True):
        instance: Profile = super().save(commit=False)
        instance.keywords = self.cleaned_data.get("keywords_text", [])
        if commit:
            instance.save()
        return instance
