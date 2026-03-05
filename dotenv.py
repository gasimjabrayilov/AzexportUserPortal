from __future__ import annotations

from pathlib import Path


def load_dotenv(path: str | Path) -> bool:
    """
    Lightweight .env loader compatible with `from dotenv import load_dotenv`.
    Only sets variables that are not already present in the environment.
    """
    import os

    p = Path(path)
    if not p.exists():
        return False

    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key and key not in os.environ:
            os.environ[key] = value
    return True

