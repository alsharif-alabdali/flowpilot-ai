import io
from typing import Optional

import PyPDF2


def extract_pdf_text(uploaded_file) -> str:
    """Extract plain text from an uploaded Streamlit PDF file object."""
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text and text.strip():
                pages.append(text.strip())
        if pages:
            return "\n\n".join(pages)
        return "No extractable text found in this PDF."
    except Exception as exc:
        return f"PDF extraction error: {exc}"


def format_file_size(size_bytes: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def truncate_text(text: str, max_chars: int = 4000) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + f"\n\n[... truncated — showing {max_chars:,} of {len(text):,} chars]"


def word_count(text: str) -> int:
    return len(text.split())


def sanitize_filename(name: str) -> str:
    return "".join(c for c in name if c.isalnum() or c in "._- ").strip()
