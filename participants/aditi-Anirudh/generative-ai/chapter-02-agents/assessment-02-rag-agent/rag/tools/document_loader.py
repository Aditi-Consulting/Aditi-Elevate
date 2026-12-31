from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader


def load_document(file_path: str):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(file_path)

    extension = path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(path))
        pages = []

        for page_number, page in enumerate(reader.pages):
            pages.append({
                "content": page.extract_text() or "",
                "page": page_number + 1
            })

        return pages

    if extension in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8")
        return [{
            "content": text,
            "page": None
        }]

    if extension == ".docx":
        document = DocxDocument(str(path))
        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )
        return [{
            "content": text,
            "page": None
        }]

    raise ValueError(
        f"Unsupported document format: {extension}"
    )
