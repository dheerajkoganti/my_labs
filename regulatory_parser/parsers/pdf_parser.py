"""PDF text extraction with pdfplumber (primary) and pypdf (fallback)."""
from __future__ import annotations
from pathlib import Path
from typing import Optional

import pdfplumber


def extract_text_from_pdf(
    path: Path,
    max_pages: int = 200,
    max_chars: int = 300_000,
) -> Optional[str]:
    """
    Extract plain text from a PDF file.

    Returns None if the file is unreadable or yields no text.
    Limits extraction to max_pages and max_chars to keep Claude context manageable.
    """
    if not path.exists():
        return None

    # ---- primary: pdfplumber (better table/column handling) ----
    text = _extract_pdfplumber(path, max_pages)

    # ---- fallback: pypdf ----
    if not text or len(text.strip()) < 100:
        text = _extract_pypdf(path, max_pages)

    if not text or len(text.strip()) < 50:
        return None

    # Normalise whitespace
    lines = [ln.strip() for ln in text.splitlines()]
    text = "\n".join(ln for ln in lines if ln)

    # Truncate to keep within model context limits
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[... text truncated ...]"

    return text


def _extract_pdfplumber(path: Path, max_pages: int) -> str:
    try:
        with pdfplumber.open(path) as pdf:
            pages = pdf.pages[:max_pages]
            parts = []
            for page in pages:
                page_text = page.extract_text(
                    layout=True,
                    x_tolerance=3,
                    y_tolerance=3,
                ) or ""
                parts.append(page_text)
            return "\n\n".join(parts)
    except Exception as exc:
        print(f"  [pdfplumber] {path.name}: {exc}")
        return ""


def _extract_pypdf(path: Path, max_pages: int) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        parts = []
        for page in reader.pages[:max_pages]:
            parts.append(page.extract_text() or "")
        return "\n\n".join(parts)
    except Exception as exc:
        print(f"  [pypdf] {path.name}: {exc}")
        return ""


def get_pdf_metadata(path: Path) -> dict:
    """Return basic PDF metadata (page count, title, author, etc.)."""
    meta: dict = {"page_count": 0, "title": "", "author": "", "subject": ""}
    try:
        with pdfplumber.open(path) as pdf:
            meta["page_count"] = len(pdf.pages)
            info = pdf.metadata or {}
            meta["title"] = info.get("Title", "") or ""
            meta["author"] = info.get("Author", "") or ""
            meta["subject"] = info.get("Subject", "") or ""
    except Exception:
        pass
    return meta
