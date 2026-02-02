"""Configuration management for applied."""

import json
from pathlib import Path

DATA_DIR = Path.home() / ".applied"
CONFIG_PATH = DATA_DIR / "config.json"


def _load_config() -> dict:
    """Load config from disk."""
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text())
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save_config(config: dict) -> None:
    """Save config to disk."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(config, indent=2))


def get(key: str, default=None):
    """Get a config value."""
    return _load_config().get(key, default)


def set(key: str, value) -> None:
    """Set a config value."""
    config = _load_config()
    config[key] = value
    _save_config(config)
