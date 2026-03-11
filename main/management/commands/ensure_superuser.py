import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db.utils import OperationalError, ProgrammingError


class Command(BaseCommand):
    help = "Create a superuser if it does not exist (env-driven, idempotent)."

    def handle(self, *args, **options):
        enabled = os.environ.get("AUTO_CREATE_SUPERUSER", "0") == "1"
        if not enabled:
            return

        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")

        if not username or not password:
            self.stderr.write(
                "AUTO_CREATE_SUPERUSER=1 but DJANGO_SUPERUSER_USERNAME/DJANGO_SUPERUSER_PASSWORD not set; skipping."
            )
            return

        try:
            User = get_user_model()
            if User.objects.filter(username=username).exists():
                return

            User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(f"Created superuser '{username}'.")
        except (OperationalError, ProgrammingError) as exc:
            # Common during first boot when migrations haven't run yet.
            self.stderr.write(f"Skipping ensure_superuser (database not ready): {exc.__class__.__name__}")

