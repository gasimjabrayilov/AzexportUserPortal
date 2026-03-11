import os

from django.core.wsgi import get_wsgi_application
from django.core.management import call_command

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "website.settings")

app = get_wsgi_application()

try:
    call_command("ensure_superuser", verbosity=0)
except Exception as exc:  # pragma: no cover
    # Never crash the function due to bootstrap helpers.
    print(f"ensure_superuser failed: {exc.__class__.__name__}: {exc}")

handler = app
