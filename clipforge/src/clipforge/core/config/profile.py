"""Profil utilisateur : toute la configuration, dans un fichier TOML lisible."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Literal

import tomli_w
from pydantic import BaseModel, Field

from clipforge.core.storage.atomic import write_text_atomic

SCHEMA_VERSION = 1
CONFIG_NAME = "config.toml"


class StorageConfig(BaseModel):
    """Dossiers lourds, chacun pouvant être sur un autre disque."""

    projects_dir: str
    models_dir: str
    temp_dir: str


class ClaudeConfig(BaseModel):
    # "claude_code" : abonnement via `claude -p` ; "api" : clé ANTHROPIC_API_KEY.
    backend: Literal["claude_code", "api"] = "claude_code"
    # Petit modèle pour le gros travail, modèle fort pour titres et correction.
    model_detect: str = "claude-haiku-5-5"
    model_titles: str = "claude-opus-5-5"
    model_correct: str = "claude-opus-5-5"


class AudioTracks(BaseModel):
    """Numéro de piste OBS (à partir de 1) pour chaque rôle ; 0 = absente."""

    mic: int = 1
    desktop: int = 2
    discord: int = 3
    music: int = 4


class Rect(BaseModel):
    """Rectangle en fractions de l'image source (0 à 1), indépendant de la résolution."""

    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    w: float = Field(gt=0, le=1)
    h: float = Field(gt=0, le=1)


class Layout(BaseModel):
    """Disposition d'une source : où est la face cam, quelle zone de jeu garder."""

    facecam: Rect
    gameplay: Rect = Rect(x=0, y=0, w=1, h=1)
    facecam_position: Literal["top", "bottom"] = "top"
    # Part de la hauteur du clip vertical occupée par la face cam.
    facecam_share: float = Field(default=0.35, gt=0, lt=1)


class TranscriptionConfig(BaseModel):
    # Langues parlées ; plusieurs langues = détection par segment.
    languages: list[str] = ["fr", "en"]
    transcribe_discord: bool = False


class Profile(BaseModel):
    schema_version: int = SCHEMA_VERSION
    twitch_channel: str = ""
    storage: StorageConfig
    claude: ClaudeConfig = ClaudeConfig()
    audio_tracks: AudioTracks = AudioTracks()
    transcription: TranscriptionConfig = TranscriptionConfig()
    # Une disposition par jeu ou type de jeu (la cam n'est pas toujours au même endroit).
    layouts: dict[str, Layout] = {}
    default_platform: str = "tiktok"


def load_profile(profile_dir: Path) -> Profile:
    with open(Path(profile_dir) / CONFIG_NAME, "rb") as fh:
        return Profile.model_validate(tomllib.load(fh))


def save_profile(profile_dir: Path, profile: Profile) -> None:
    profile_dir = Path(profile_dir)
    profile_dir.mkdir(parents=True, exist_ok=True)
    data = profile.model_dump(mode="json", exclude_none=True)
    write_text_atomic(profile_dir / CONFIG_NAME, tomli_w.dumps(data))
