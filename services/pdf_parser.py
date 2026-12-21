"""PDF resume text extraction."""

from io import BytesIO

from pypdf import PdfReader


class PDFParseError(ValueError):
    """Raised when a PDF cannot be read or contains no usable text."""


def extract_text(file_bytes: bytes) -> str:
    if not file_bytes:
        raise PDFParseError("The uploaded PDF is empty.")

    try:
        reader = PdfReader(BytesIO(file_bytes))
        text_parts = [page.extract_text() or "" for page in reader.pages]
    except Exception as exc:
        raise PDFParseError("The uploaded PDF is corrupted or cannot be read.") from exc

    text = "\n".join(text_parts).strip()
    if len(text) < 40:
        raise PDFParseError(
            "No readable text was found. Please upload a text-based PDF instead of a scanned image."
        )
    return text
