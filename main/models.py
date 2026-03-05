from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")

    full_name = models.CharField(max_length=200, blank=True)
    position = models.CharField(max_length=200, blank=True)
    company_name = models.CharField(max_length=200, blank=True)
    company_address = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    services_text = models.TextField(max_length=4000, blank=True)
    website = models.URLField(max_length=500, blank=True)

    # Practical approach: store keywords as a JSON array of strings.
    # Pros: simple, no extra tables; Cons: harder to query/filter at scale.
    keywords = models.JSONField(default=list, blank=True)

    def __str__(self) -> str:
        return f"Profile({self.user_id})"


def _profile_image_upload_to(instance: "ProfileImage", filename: str) -> str:
    return f"profile/example_pics/user_{instance.profile.user_id}/{filename}"


class ProfileImage(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="images")
    image = models.FileField(
        upload_to=_profile_image_upload_to,
        validators=[FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "gif", "webp"])],
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"ProfileImage({self.profile_id})"
