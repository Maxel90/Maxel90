import shutil

import pytest

from clipforge import cli
from clipforge.core.config import pointer
from clipforge.core.config.profile import load_profile
from clipforge.core.storage import roots as R


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv(pointer.ENV_POINTER_DIR, str(tmp_path / "pointer"))
    monkeypatch.delenv(pointer.ENV_PROFILE_DIR, raising=False)
    dirs = {
        # Espaces et caractères spéciaux, comme sur un vrai disque Windows.
        "profile": tmp_path / "Mon profil (été)",
        "projects": tmp_path / "disque D" / "projets & clips",
        "models": tmp_path / "modèles",
        "temp": tmp_path / "temp",
    }
    argv = ["init"]
    for k, v in dirs.items():
        argv += [f"--{k}", str(v)]
    cli.main(argv)
    return dirs


def test_init_creates_profile(env):
    assert pointer.read_profile_dir() == env["profile"]
    profile = load_profile(env["profile"])
    assert profile.storage.projects_dir == str(env["projects"])
    assert profile.claude.backend == "claude_code"
    assert profile.audio_tracks.music == 4
    statuses = R.check_roots(R.roots_of(env["profile"], profile))
    assert all(s.available and s.free_bytes > 0 for s in statuses)
    R.require_roots(statuses)


def test_init_refuses_to_overwrite(env):
    with pytest.raises(SystemExit):
        cli.main(["init", "--profile", str(env["profile"]), "--projects", "x",
                  "--models", "y", "--temp", "z"])


def test_missing_disk_is_reported_and_nothing_recreated(env):
    shutil.rmtree(env["projects"])
    profile = load_profile(env["profile"])
    statuses = R.check_roots(R.roots_of(env["profile"], profile))
    with pytest.raises(R.StorageUnavailable, match="projets"):
        R.require_roots(statuses)
    assert not env["projects"].exists()
    # Reprise : le disque revient, tout refonctionne.
    R.init_root(env["projects"])
    R.require_roots(R.check_roots(R.roots_of(env["profile"], profile)))


def test_not_enough_space_blocks(env):
    profile = load_profile(env["profile"])
    roots = R.roots_of(env["profile"], profile)
    statuses = R.check_roots(roots, needed={"temp": 10**18})
    with pytest.raises(R.StorageUnavailable, match="Espace insuffisant"):
        R.require_roots(statuses)


def test_set_dir(env, tmp_path):
    cli.main(["set-dir", "models", str(tmp_path / "autre disque" / "modèles")])
    profile = load_profile(env["profile"])
    assert profile.storage.models_dir.endswith("modèles")
    assert R.is_available(profile.storage.models_dir)
