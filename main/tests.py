from __future__ import annotations

import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Profile, ProfileImage


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class AuthAndProfileTests(TestCase):
    def test_registration_works(self):
        resp = self.client.post(
            reverse("register"),
            {
                "username": "alice",
                "email": "alice@example.com",
                "password1": "StrongPass123!234",
                "password2": "StrongPass123!234",
            },
        )
        self.assertRedirects(resp, reverse("profile"))
        self.assertTrue(User.objects.filter(username="alice").exists())

        # First visit auto-creates the profile.
        user = User.objects.get(username="alice")
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_login_works(self):
        User.objects.create_user(username="bob", password="StrongPass123!234")
        resp = self.client.post(
            reverse("login"),
            {"username": "bob", "password": "StrongPass123!234"},
        )
        self.assertRedirects(resp, reverse("profile"))

    def test_profile_requires_auth(self):
        resp = self.client.get(reverse("profile"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("login"), resp["Location"])

    def test_profile_create_update_works(self):
        user = User.objects.create_user(username="carol", password="StrongPass123!234")
        self.client.login(username="carol", password="StrongPass123!234")

        # GET creates profile
        self.client.get(reverse("profile"))
        profile = Profile.objects.get(user=user)
        self.assertEqual(profile.full_name, "")

        resp = self.client.post(
            reverse("profile"),
            {
                "full_name": "Carol Smith",
                "position": "Manager",
                "company_name": "Example Co",
                "company_address": "123 Main St",
                "phone": "555-1234",
                "services_text": "Export services",
                "website": "https://example.com",
                "keywords_text": "logistics, export, packaging",
            },
        )
        self.assertRedirects(resp, reverse("profile"))
        profile.refresh_from_db()
        self.assertEqual(profile.full_name, "Carol Smith")
        self.assertEqual(profile.keywords, ["logistics", "export", "packaging"])

    def test_image_upload_works(self):
        user = User.objects.create_user(username="dave", password="StrongPass123!234")
        self.client.login(username="dave", password="StrongPass123!234")
        self.client.get(reverse("profile"))

        # Minimal 1x1 PNG file bytes.
        png_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\x0cIDATx\x9cc``\x00\x00"
            b"\x00\x02\x00\x01\xe2!\xbc3\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        upload = SimpleUploadedFile("test.png", png_bytes, content_type="image/png")

        resp = self.client.post(
            reverse("profile"),
            {
                "full_name": "",
                "position": "",
                "company_name": "",
                "company_address": "",
                "phone": "",
                "services_text": "",
                "website": "",
                "keywords_text": "",
                "example_pics": upload,
            },
        )
        self.assertRedirects(resp, reverse("profile"))
        profile = Profile.objects.get(user=user)
        self.assertEqual(ProfileImage.objects.filter(profile=profile).count(), 1)
