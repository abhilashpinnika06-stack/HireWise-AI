from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

import fitz  # PyMuPDF
from docx import Document


class DocumentExtractionError(Exception):
    """Raised when a resume file is corrupted, unreadable, or empty."""


@dataclass
class ExtractedDocument:
    text: str
    page_count: int
    file_type: str
    word_count: int


def _clean_text(raw: str) -> str:
    text = raw.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf(file_path: Path) -> ExtractedDocument:
    try:
        doc = fitz.open(str(file_path))
    except Exception as exc:
        raise DocumentExtractionError(f"Could not open PDF file (possibly corrupted): {exc}") from exc

    try:
        if doc.is_encrypted:
            raise DocumentExtractionError("PDF is password-protected or encrypted. Please upload an unlocked PDF.")
        pages: list[str] = []
        for page in doc:
            pages.append(page.get_text("text"))
        page_count = len(doc)
    except DocumentExtractionError:
        raise
    except Exception as exc:
        raise DocumentExtractionError(f"Failed while reading PDF pages: {exc}") from exc
    finally:
        doc.close()

    cleaned = _clean_text("\n\n".join(pages))
    if not cleaned:
        raise DocumentExtractionError(
            "No extractable text found in PDF. If this is a scanned image PDF, please upload a text-based PDF or DOCX."
        )
    return ExtractedDocument(
        text=cleaned,
        page_count=max(page_count, 1),
        file_type="pdf",
        word_count=len(cleaned.split()),
    )


def extract_docx(file_path: Path) -> ExtractedDocument:
    try:
        doc = Document(str(file_path))
    except Exception as exc:
        raise DocumentExtractionError(f"Could not open DOCX file (possibly corrupted): {exc}") from exc

    parts: list[str] = []
    for para in doc.paragraphs:
        if para.text and para.text.strip():
            parts.append(para.text.strip())

    # Include table contents (common in structured resumes)
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)

    cleaned = _clean_text("\n".join(parts))
    if not cleaned:
        raise DocumentExtractionError("The uploaded DOCX document contains no readable text.")

    approx_pages = max(1, (len(cleaned.split()) + 399) // 400)
    return ExtractedDocument(
        text=cleaned,
        page_count=approx_pages,
        file_type="docx",
        word_count=len(cleaned.split()),
    )


def extract_resume_text(file_path: Path) -> ExtractedDocument:
    if not file_path.exists() or file_path.stat().st_size == 0:
        raise DocumentExtractionError("Uploaded file is empty (0 bytes).")

    ext = file_path.suffix.lower().lstrip(".")
    if ext == "pdf":
        return extract_pdf(file_path)
    if ext == "docx":
        return extract_docx(file_path)
    raise DocumentExtractionError(f"Unsupported file format '.{ext}'. Upload PDF or DOCX.")
