import json
import os
import sys
from pathlib import Path

# --- Constants & Paths ---
MYUMBC_BASE = "https://my.umbc.edu"
SCRIPT_DIR = Path(__file__).parent.parent.resolve()
SESSION_DIR = SCRIPT_DIR / ".session"
OUTPUT_DIR = SCRIPT_DIR / "output"
CONFIG_FILE = SCRIPT_DIR / "config.json"

DEFAULT_BLANK_CONFIG = {
    "auto_login": {
        "username": "",
        "password": ""
    },
    "telegram": {
        "enabled": False,
        "bot_token": "",
        "admin_chat_id": None
    },
    "default_view": "profile",
    "timeout_seconds": 10
}

LOGIN_INDICATORS = ["login", "sso", "accounts.google", "webauth", "duosecurity", "idp/profile", "saml"]


def ensure_config_exists(notify: bool = True) -> tuple[bool, dict]:
    """Ensure config.json exists. If missing, create a default template."""
    if not CONFIG_FILE.exists():
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(DEFAULT_BLANK_CONFIG, indent=2))
        if notify:
            print(f"⚠️ Created template configuration at: {CONFIG_FILE.name}")
        return True, dict(DEFAULT_BLANK_CONFIG)
    return False, load_config()


def load_config() -> dict:
    """Load configuration from config.json."""
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text())
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            print("⚠️ Warning: config.json is corrupt. Using defaults.")
    return dict(DEFAULT_BLANK_CONFIG)


def has_auto_login_credentials(config: dict | None = None) -> bool:
    """Check if valid auto_login credentials (username and password) exist."""
    cfg = config if config is not None else load_config()
    auto = cfg.get("auto_login", {})
    if not isinstance(auto, dict):
        return False
    usr = str(auto.get("username") or "").strip()
    pwd = str(auto.get("password") or "").strip()
    return bool(usr and pwd)


def save_auto_login_credentials(username: str, password: str) -> None:
    """Save or update auto_login credentials in config.json."""
    data = load_config()
    if not data:
        data = dict(DEFAULT_BLANK_CONFIG)
    if "auto_login" not in data or not isinstance(data["auto_login"], dict):
        data["auto_login"] = {}
    data["auto_login"]["username"] = username.strip()
    data["auto_login"]["password"] = password
    CONFIG_FILE.write_text(json.dumps(data, indent=2))
    print("   💾 Saved credentials to config.json.")
