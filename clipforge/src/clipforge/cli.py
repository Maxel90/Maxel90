"""Ligne de commande minimale (l'interface graphique arrive à l'étape 8)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from clipforge.core.config import pointer
from clipforge.core.config.profile import (
    CONFIG_NAME,
    Profile,
    StorageConfig,
    load_profile,
    save_profile,
)
from clipforge.core.storage import roots as R


def _abs(p: str) -> Path:
    return Path(p).expanduser().resolve()


def _load() -> tuple[Path, Profile]:
    profile_dir = pointer.read_profile_dir()
    if profile_dir is None:
        sys.exit("clipforge n'est pas encore configuré. Lance d'abord : clipforge init")
    if not R.is_available(profile_dir) or not (profile_dir / CONFIG_NAME).is_file():
        sys.exit(
            f"Dossier du profil introuvable : {profile_dir}\n"
            "Le disque est peut-être débranché. Rebranche-le, ou relance "
            "« clipforge init » pour choisir un autre dossier."
        )
    return profile_dir, load_profile(profile_dir)


def cmd_init(args: argparse.Namespace) -> None:
    def ask(value: str | None, label: str) -> Path:
        while not value:
            value = input(f"Dossier {label} : ").strip().strip('"')
        return _abs(value)

    profile_dir = ask(args.profile, "du profil (petit)")
    if (profile_dir / CONFIG_NAME).exists() and not args.force:
        sys.exit(
            f"Un profil existe déjà dans {profile_dir}. "
            "Ajoute --force pour le remplacer."
        )
    dirs = {
        "projects": ask(args.projects, "des projets (lourd)"),
        "models": ask(args.models, "des modèles (lourd)"),
        "temp": ask(args.temp, "temporaire (lourd)"),
    }
    for path in (profile_dir, *dirs.values()):
        R.init_root(path)
    profile = Profile(
        storage=StorageConfig(
            projects_dir=str(dirs["projects"]),
            models_dir=str(dirs["models"]),
            temp_dir=str(dirs["temp"]),
        )
    )
    save_profile(profile_dir, profile)
    pointer.write_profile_dir(profile_dir)
    print(f"Profil créé : {profile_dir / CONFIG_NAME}")
    cmd_status(args)


def cmd_status(_: argparse.Namespace) -> None:
    profile_dir, profile = _load()
    for st in R.check_roots(R.roots_of(profile_dir, profile)):
        state = f"{R.human(st.free_bytes)} libres" if st.available else "INTROUVABLE"
        print(f"{R.LABELS[st.role]:<11} {st.path}  ({state})")
    print(f"moteur Claude : {profile.claude.backend}")


def cmd_set_dir(args: argparse.Namespace) -> None:
    profile_dir, profile = _load()
    new = _abs(args.path)
    R.init_root(new)
    setattr(profile.storage, f"{args.role}_dir", str(new))
    save_profile(profile_dir, profile)
    print(
        f"Dossier {R.LABELS[args.role]} : {new}\n"
        "Les fichiers existants n'ont pas été déplacés "
        "(la fonction « déplacer » arrive à l'étape 9)."
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="clipforge")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="premier lancement : choisir les dossiers")
    for name in ("profile", "projects", "models", "temp"):
        p.add_argument(f"--{name}")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("status", help="dossiers choisis et espace libre")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("set-dir", help="changer un dossier de stockage")
    p.add_argument("role", choices=["projects", "models", "temp"])
    p.add_argument("path")
    p.set_defaults(func=cmd_set_dir)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
