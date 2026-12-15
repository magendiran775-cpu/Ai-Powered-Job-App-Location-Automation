from pathlib import Path

from docx import Document
from pypdf import PdfReader


def read_resume(path):
    resume_path = Path(path).expanduser()
    if not resume_path.is_file():
        raise FileNotFoundError("Resume file was not found.")

    suffix = resume_path.suffix.lower()
    if suffix == ".txt":
        text = resume_path.read_text(encoding="utf-8")
    elif suffix == ".pdf":
        text = "\n".join(page.extract_text() or "" for page in PdfReader(resume_path).pages)
    elif suffix == ".docx":
        document = Document(resume_path)
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    else:
        raise ValueError("Resume must be a .txt, .pdf, or .docx file.")

    text = text.strip()
    if not text:
        raise ValueError("No readable text was found in the resume.")
    return text
