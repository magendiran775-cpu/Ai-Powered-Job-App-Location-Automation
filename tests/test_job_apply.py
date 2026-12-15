import unittest

from job_apply import parse_roles


class JobApplyTests(unittest.TestCase):
    def test_parse_roles_handles_comma_separated_values(self):
        self.assertEqual(
            parse_roles("Data Analyst, Python Developer,  "),
            ["Data Analyst", "Python Developer"],
        )


if __name__ == "__main__":
    unittest.main()
