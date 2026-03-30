"""
NextAura Environment Loader
============================
Loads .env files into os.environ without any external dependencies.
Called at the top of every repo's entry point.

Usage:
    from nextaura_cloud.env_loader import load_env
    load_env()  # loads .env from current directory
    load_env("/path/to/.env")  # loads specific file
"""

import os
from pathlib import Path


def load_env(env_path: str = ".env") -> dict:
    """
    Parse a .env file and set values in os.environ.
    Returns dict of loaded key-value pairs (values masked for logging).
    Skips comments (#) and empty lines.
    Does NOT override existing env vars.
    """
    loaded = {}
    path = Path(env_path)

    if not path.exists():
        template = path.parent / ".env.template"
        if template.exists():
            print(f"[env] .env not found. Copy .env.template to .env and fill in values:")
            print(f"      cp {template} {path}")
        return loaded

    with open(path) as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue

            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()

            # Remove surrounding quotes
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                value = value[1:-1]

            # Don't override existing env vars
            if key not in os.environ:
                os.environ[key] = value
                loaded[key] = f"{value[:4]}...{value[-4:]}" if len(value) > 12 else "****"

    if loaded:
        print(f"[env] Loaded {len(loaded)} vars from {path}")
    return loaded
