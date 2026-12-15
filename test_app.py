import unittest
from unittest.mock import patch

import app as app_module


class SetupAppTests(unittest.TestCase):
    def setUp(self):
        app_module.app.config["TESTING"] = True
        app_module.bot_process = None
        self.client = app_module.app.test_client()

    def tearDown(self):
        app_module.bot_process = None

    def test_setup_page_renders_ai_data_consent(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Google Gemini", response.data)

    @patch("app.config_store.save_config")
    def test_ai_matching_requires_resume_and_api_key(self, save_config):
        response = self.client.post(
            "/submit",
            data={
                "user_id": "candidate@example.com",
                "password": "password",
                "roles": "Data Analyst",
                "ai_consent": "on",
            },
        )

        self.assertEqual(response.status_code, 400)
        save_config.assert_not_called()

    @patch("app.subprocess.Popen")
    @patch("app.config_store.save_config")
    def test_valid_setup_saves_and_starts_assistant(self, save_config, popen):
        response = self.client.post(
            "/submit",
            data={
                "user_id": "candidate@example.com",
                "password": "password",
                "roles": "Data Analyst, Python Developer",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"will not submit", response.data)
        save_config.assert_called_once()
        popen.assert_called_once()


if __name__ == "__main__":
    unittest.main()
