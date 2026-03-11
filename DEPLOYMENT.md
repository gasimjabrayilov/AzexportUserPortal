# Deployment (Vercel)

This project is deployed to Vercel using a Python Serverless Function (`api/index.py`) configured by `vercel.json`.

## Required environment variables

Set these in your Vercel Project Settings → Environment Variables:

- `SECRET_KEY` (required for production)
- `DEBUG` (recommended `0` on production)
- `DATABASE_URL` (recommended; PostgreSQL on production)

Optional but commonly needed:

- `ALLOWED_HOSTS` (comma-separated; if unset on Vercel we allow `.vercel.app`)
- `CSRF_TRUSTED_ORIGINS` (comma-separated, e.g. `https://your-domain.com`)

Optional (one-time bootstrap):

- `AUTO_CREATE_SUPERUSER` set to `1` to enable the bootstrap helper
- `DJANGO_SUPERUSER_USERNAME`
- `DJANGO_SUPERUSER_PASSWORD`
- `DJANGO_SUPERUSER_EMAIL` (optional)

## Notes

- If `DATABASE_URL` is not set, the app falls back to SQLite.
  - On Vercel, the fallback DB is placed under `/tmp/db.sqlite3` because the deployed filesystem is read-only.
  - For real production usage, use Postgres and run migrations as part of your release process.
- File uploads to `MEDIA_ROOT` are not durable on serverless platforms. Use an external storage (S3/R2/etc.) for user-uploaded files.
- If you use `AUTO_CREATE_SUPERUSER=1`, disable it after the first successful creation (and rotate the password).

## Debugging a crash

On Vercel: Project → Deployments → (select the deployment) → Functions → view the function logs/stack trace.
