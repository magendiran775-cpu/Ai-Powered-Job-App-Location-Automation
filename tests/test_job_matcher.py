import unittest
from unittest.mock import Mock, patch

import requests

from job_matcher import JobMatchError, match_job


class JobMatcherTests(unittest.TestCase):
    @patch("job_matcher.requests.post")
    def test_returns_gemini_match_summary(self, post):
        response = Mock()
        response.json.return_value = {
            "candidates": [
                {"content": {"parts": [{"text": "Match: 82/100"}]}}
            ]
        }
        post.return_value = response

        result = match_job("resume text", "job text", "api-key")

        self.assertEqual(result, "Match: 82/100")
        response.raise_for_status.assert_called_once()
        self.assertEqual(
            post.call_args.kwargs["headers"]["x-goog-api-key"],
            "api-key",
        )

    @patch("job_matcher.requests.post")
    def test_reports_api_failures(self, post):
        post.side_effect = requests.Timeout("timed out")

        with self.assertRaisesRegex(JobMatchError, "Gemini request failed"):
            match_job("resume text", "job text", "api-key")


if __name__ == "__main__":
    unittest.main()
