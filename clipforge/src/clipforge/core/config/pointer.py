"""Pointeur vers le dossier du profil.

C'est le SEUL emplacement fixe de l'application : un petit fichier JSON dans
le dossier de configuration de l'utilisateur (%APPDATA% sous Windows) qui dit
où se trouve le profil. Tout le reste est lu depuis le profil.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from platformdirs import user_config_dir

from clipforge.core.storage.atomic import write_text_atomic

ENV_PROFILE_DIR = "CLIPFORGE_PROFILE_DIR"
ENV_POINTER_DIR = "CLIPFORGE_POINTER_DIR"


def pointer_file() -> Path:
    base = os.environ.get(ENV_POINTER_DIR) or user_config_dir(
        "clipforge", appauthor=False, roaming=True
    )
    return Path(base) / "pointer.json"


def read_profile_dir() -> Path | None:
    """Dossier du profil, ou None si l'application n'a jamais été initialisée."""
    env = os.environ.get(ENV_PROFILE_DIR)
    if env:
        return Path(env)
    f = pointer_file()
    if not f.is_file():
        return None
    try:
        value = json.loads(f.read_text(encoding="utf-8")).get("profile_dir")
    except (json.JSONDecodeError, OSError):
        return None
    return Path(value) if value else None


def write_profile_dir(profile_dir: Path) -> None:
    f = pointer_file()
    f.parent.mkdir(parents=True, exist_ok=True)
    write_text_atomic(f, json.dumps({"profile_dir": str(profile_dir)}, indent=2))
