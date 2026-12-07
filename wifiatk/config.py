"""Local configuration and XDG-style paths."""

import json
import os
import stat
import time
from pathlib import Path

from .i18n import detect_lang

APP_DIR_NAME = "wifiatk"


def _env_path(name):
    value = os.environ.get(name)
    return Path(value).expanduser() if value else None


def home_dir():
    return _env_path("WIFIATK_HOME") or Path.home()


def config_dir():
    return _env_path("WIFIATK_CONFIG_DIR") or (home_dir() / ".config" / APP_DIR_NAME)


def data_dir():
    return _env_path("WIFIATK_DATA_DIR") or (home_dir() / ".local" / "share" / APP_DIR_NAME)


def cache_dir():
    return _env_path("WIFIATK_CACHE_DIR") or (home_dir() / ".cache" / APP_DIR_NAME)


def state_dir():
    return data_dir() / "state"


def log_dir():
    return data_dir() / "logs"


def reports_dir():
    return data_dir() / "reports"


def config_path():
    return config_dir() / "config.json"


def default_config():
    return {
        "version": 1,
        "lang": None,
        "iface": None,
        "engine_path": None,
        "python_cmd": None,
        "accepted_terms": False,
        "accepted_at": None,
        "demo": False,
    }


def ensure_dirs():
    for path in (config_dir(), data_dir(), cache_dir(), state_dir(), log_dir(), reports_dir()):
        path.mkdir(parents=True, exist_ok=True)
        try:
            path.chmod(0o700)
        except OSError:
            pass


def load_config():
    cfg = default_config()
    path = config_path()
    try:
        with path.open("r", encoding="utf-8") as handle:
            stored = json.load(handle)
        if isinstance(stored, dict):
            cfg.update({k: v for k, v in stored.items() if k in cfg or k.startswith("_")})
    except FileNotFoundError:
        pass
    except (OSError, ValueError):
        # A corrupt config must never stop the CLI.
        pass
    if not cfg.get("lang"):
        cfg["lang"] = detect_lang(None)
    return cfg


def save_config(cfg):
    ensure_dirs()
    path = config_path()
    tmp = path.with_suffix(".tmp")
    payload = json.dumps(cfg, indent=2, ensure_ascii=False, sort_keys=True)
    with tmp.open("w", encoding="utf-8") as handle:
        handle.write(payload + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    try:
        tmp.chmod(stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    os.replace(str(tmp), str(path))


def update_config(**changes):
    cfg = load_config()
    cfg.update(changes)
    save_config(cfg)
    return cfg


def accept_terms(cfg=None):
    cfg = cfg or load_config()
    cfg["accepted_terms"] = True
    cfg["accepted_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    save_config(cfg)
    return cfg


def reset_terms(cfg=None):
    cfg = cfg or load_config()
    cfg["accepted_terms"] = False
    cfg["accepted_at"] = None
    save_config(cfg)
    return cfg
