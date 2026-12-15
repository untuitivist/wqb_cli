from __future__ import annotations

import json
import os
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PACKAGE_ROOT.parent
LOCAL_ROOT = Path(os.environ.get("WQB_HOME") or PACKAGE_ROOT / "local").expanduser().absolute()
RESOURCES_ROOT = PACKAGE_ROOT / "resources"

DEFAULT_ENV_PATH = LOCAL_ROOT / ".env"
LEGACY_ROOT = LOCAL_ROOT if os.environ.get("WQB_HOME") else REPO_ROOT
LEGACY_ENV_PATH = LEGACY_ROOT / ".env"

DEFAULT_CONFIG_PATH = LOCAL_ROOT / "config.json"

DEFAULT_AUTH_DIR = LOCAL_ROOT / "auth"
DEFAULT_COOKIE_PATH = DEFAULT_AUTH_DIR / "cookies.json"
LEGACY_COOKIE_PATH = LEGACY_ROOT / ".wqb_cli_auth" / "cookies.json"


def data_paths(config: Path = DEFAULT_CONFIG_PATH) -> dict[str, Path]:
    directory = os.environ.get("WQB_DATA_DIR")
    if not directory and config.is_file():
        try:
            settings = json.loads(config.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError:
            # Leave config init --force available for repairing a malformed file.
            settings = {}
        paths = settings.get("paths") if isinstance(settings, dict) else None
        if isinstance(paths, dict) and isinstance(paths.get("data_dir"), str):
            directory = paths["data_dir"]
    root = Path(directory or LOCAL_ROOT).expanduser().absolute()
    return {
        "data_dir": root,
        "community": root / "community" / "community.sqlite3",
        "scope": root / "data_all",
        "simulations": root / "sqlitesimu" / "simulations.sqlite3",
        "os": root / "os" / "alphas.sqlite3",
        "research": root / "research" / "experiments.sqlite3",
    }


_DATA_PATHS = data_paths()
DEFAULT_COMMUNITY_SQLITE_PATH = _DATA_PATHS["community"]
DEFAULT_COMMUNITY_DIR = DEFAULT_COMMUNITY_SQLITE_PATH.parent
DEFAULT_SCOPE_DIR = _DATA_PATHS["scope"]
DEFAULT_SCOPE_INFO_PATH = DEFAULT_SCOPE_DIR / "info_data.bin"
DEFAULT_SCOPE_ALL_DATA_PATH = DEFAULT_SCOPE_DIR / "all_data.pickle"
DEFAULT_SIMULATION_DB = _DATA_PATHS["simulations"]
DEFAULT_OS_DB = _DATA_PATHS["os"]
DEFAULT_RESEARCH_DB = _DATA_PATHS["research"]


def community_database(path: str | None) -> Path:
    return Path(path or os.environ.get("WQB_COMMUNITY_SQLITE") or DEFAULT_COMMUNITY_SQLITE_PATH)
