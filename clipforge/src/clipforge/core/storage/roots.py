"""Dossiers de stockage : présence, espace libre, espace nécessaire.

Chaque dossier choisi reçoit un petit fichier marqueur à sa création. Si le
marqueur est introuvable plus tard, le disque est considéré comme absent
(disque externe débranché) : on ne recrée rien et on n'écrit rien.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from clipforge.core.config.profile import Profile

MARKER = ".clipforge-root"
ROLES = ("profile", "projects", "models", "temp")
LABELS = {
    "profile": "profil",
    "projects": "projets",
    "models": "modèles",
    "temp": "temporaire",
}


class StorageUnavailable(Exception):
    """Un dossier de stockage est introuvable (disque débranché ?)."""


@dataclass
class RootStatus:
    role: str
    path: Path
    available: bool
    free_bytes: int | None = None
    needed_bytes: int = 0

    @property
    def enough(self) -> bool:
        return self.available and (self.free_bytes or 0) >= self.needed_bytes


def roots_of(profile_dir: Path, profile: Profile) -> dict[str, Path]:
    s = profile.storage
    return {
        "profile": Path(profile_dir),
        "projects": Path(s.projects_dir),
        "models": Path(s.models_dir),
        "temp": Path(s.temp_dir),
    }


def init_root(path: Path) -> None:
    """Crée le dossier (premier choix ou changement volontaire) et pose le marqueur."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    (path / MARKER).touch()


def is_available(path: Path) -> bool:
    try:
        return (Path(path) / MARKER).is_file()
    except OSError:
        return False


def check_roots(
    roots: dict[str, Path], needed: dict[str, int] | None = None
) -> list[RootStatus]:
    needed = needed or {}
    out = []
    for role, path in roots.items():
        ok = is_available(path)
        free = shutil.disk_usage(path).free if ok else None
        out.append(RootStatus(role, path, ok, free, needed.get(role, 0)))
    # Deux dossiers sur le même disque se partagent l'espace libre.
    by_disk: dict[int, list[RootStatus]] = {}
    for st in out:
        if st.available:
            by_disk.setdefault(st.path.stat().st_dev, []).append(st)
    for group in by_disk.values():
        total = sum(st.needed_bytes for st in group)
        for st in group:
            st.needed_bytes = total
    return out


def require_roots(statuses: list[RootStatus]) -> None:
    """Bloque avec un message clair si un disque manque ou si la place est insuffisante."""
    problems = []
    for st in statuses:
        label = LABELS[st.role]
        if not st.available:
            problems.append(
                f"Dossier {label} introuvable : {st.path}\n"
                "  Le disque est peut-être débranché. Rebranche-le puis relance : "
                "rien n'a été modifié."
            )
        elif not st.enough:
            problems.append(
                f"Espace insuffisant pour le dossier {label} ({st.path}) : "
                f"{human(st.free_bytes or 0)} libres, {human(st.needed_bytes)} nécessaires."
            )
    if problems:
        raise StorageUnavailable("\n".join(problems))


def human(n: int) -> str:
    value = float(n)
    for unit in ("o", "Ko", "Mo", "Go"):
        if value < 1024:
            return f"{value:.0f} {unit}" if unit == "o" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} To"
