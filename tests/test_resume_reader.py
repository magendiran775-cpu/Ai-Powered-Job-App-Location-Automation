import tempfile
import unittest
from pathlib import Path

from resume_reader import read_resume


class ResumeReaderTests(unittest.TestCase):
    def test_reads_text_resume(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "resume.txt"
            path.write_text("Python developer", encoding="utf-8")
            self.assertEqual(read_resume(str(path)), "Python developer")

    def test_rejects_unsupported_resume_format(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "resume.rtf"
            path.write_text("text", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must be a"):
                read_resume(str(path))


if __name__ == "__main__":
    unittest.main()
