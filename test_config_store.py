import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import config_store


class ConfigStoreTests(unittest.TestCase):
    def test_secrets_are_kept_out_of_json_and_loaded_from_credential_store(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            secrets = {
                "password": "not-plain-text",
                "api_key": "gemini-secret",
                "telegram_token": "telegram-secret",
                "chat_id": "12345",
            }
            with (
                patch.object(config_store, "CONFIG_PATH", config_path),
                patch.object(config_store.keyring, "set_password") as set_password,
                patch.object(config_store.keyring, "delete_password"),
                patch.object(config_store.keyring, "get_password") as get_password,
            ):
                config_store.save_config(
                    {"user_id": "person@example.com", **secrets}
                )
                stored_json = config_path.read_text(encoding="utf-8")
                self.assertNotIn("not-plain-text", stored_json)
                self.assertNotIn("gemini-secret", stored_json)
                self.assertEqual(set_password.call_count, len(secrets))

                get_password.side_effect = lambda _service, field: secrets[field]
                loaded = config_store.load_config()

            self.assertEqual(loaded["password"], "not-plain-text")
            self.assertEqual(loaded["api_key"], "gemini-secret")
            self.assertEqual(loaded["user_id"], "person@example.com")


if __name__ == "__main__":
    unittest.main()
