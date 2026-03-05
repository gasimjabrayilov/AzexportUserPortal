from __future__ import annotations

from urllib.parse import parse_qs, urlparse


def config(*, env: str = "DATABASE_URL", default: str | None = None, conn_max_age: int = 0):
    """
    Minimal, local-compatible subset of dj-database-url's `config()`.

    Supports:
      - postgresql://USER:PASSWORD@HOST:PORT/NAME
      - sqlite:////absolute/path.sqlite3
    """
    import os

    url = os.environ.get(env) or default
    if not url:
        raise ValueError(f"Missing {env} and no default provided")

    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    query = parse_qs(parsed.query, keep_blank_values=True)

    def _get_q(key: str) -> str | None:
        values = query.get(key)
        if not values:
            return None
        return values[0]

    if scheme in {"postgres", "postgresql"}:
        engine = "django.db.backends.postgresql"
        name = (parsed.path or "").lstrip("/")
        options: dict[str, object] = {}

        # Map common libpq-style parameters into Django OPTIONS.
        # Supabase commonly requires sslmode=require.
        sslmode = _get_q("sslmode")
        if sslmode:
            options["sslmode"] = sslmode

        # PgBouncer transaction pooling can break prepared statements.
        prepare_threshold = _get_q("prepare_threshold")
        if prepare_threshold is not None and prepare_threshold != "":
            try:
                options["prepare_threshold"] = int(prepare_threshold)
            except ValueError:
                options["prepare_threshold"] = prepare_threshold

        # Pass through any other query params (first value only).
        for key, values in query.items():
            if key in {"sslmode", "prepare_threshold"}:
                continue
            if not values:
                continue
            options[key] = values[0]

        return {
            "ENGINE": engine,
            "NAME": name,
            "USER": parsed.username or "",
            "PASSWORD": parsed.password or "",
            "HOST": parsed.hostname or "",
            "PORT": str(parsed.port or ""),
            "CONN_MAX_AGE": conn_max_age,
            "OPTIONS": options,
        }

    if scheme == "sqlite":
        engine = "django.db.backends.sqlite3"
        # sqlite:////absolute/path.db -> parsed.path is /absolute/path.db
        name = parsed.path
        return {"ENGINE": engine, "NAME": name}

    raise ValueError(f"Unsupported database scheme: {scheme!r}")
