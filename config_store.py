import json
import os
from pathlib import Path

import keyring
from keyring.errors import PasswordDeleteError


SERVICE_NAME = "vanmam-on-ai-linkedin-jobapply-bot"
SECRET_FIELDS = ("password", "api_key", "telegram_token", "chat_id")
CONFIG_PATH = (
    Path(os.environ.get("LOCALAPPDATA", Path.home()))
    / "VanmamOnAI"
    / "config.json"
)


def load_config():
    if not CONFIG_PATH.exists():
        return {}

    with CONFIG_PATH.open("r", encoding="utf-8") as config_file:
        config = json.load(config_file)

    for field in SECRET_FIELDS:
        config[field] = keyring.get_password(SERVICE_NAME, field) or ""
    return config


def save_config(config):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    public_config = {
        key: value for key, value in config.items() if key not in SECRET_FIELDS
    }

    temp_path = CONFIG_PATH.with_suffix(".tmp")
    with temp_path.open("w", encoding="utf-8") as config_file:
        json.dump(public_config, config_file, indent=2)
    temp_path.replace(CONFIG_PATH)

    for field in SECRET_FIELDS:
        value = config.get(field, "").strip()
        if value:
            keyring.set_password(SERVICE_NAME, field, value)
        else:
            try:
                keyring.delete_password(SERVICE_NAME, field)
            except PasswordDeleteError:
                pass
