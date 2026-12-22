"""PDF resume text extraction."""

from io import BytesIO

from pypdf import PdfReader


class PDFParseError(ValueError):
    """Raised when a PDF cannot be read or contains no usable text."""


def extract_text(file_bytes: bytes) -> str:
    if not file_bytes:
        raise PDFParseError("The uploaded PDF is empty.")

    if not file_bytes.lstrip().startswith(b"%PDF-"):
        raise PDFParseError("The uploaded file is not a valid PDF.")

    try:
        reader = PdfReader(BytesIO(file_bytes), strict=False)
        if reader.is_encrypted:
            try:
                decrypted = reader.decrypt("")
            except Exception as exc:
                raise PDFParseError(
                    "This PDF is password-protected. Upload an unlocked copy."
                ) from exc
            if decrypted == 0:
                raise PDFParseError(
                    "This PDF is password-protected. Upload an unlocked copy."
                )

        text_parts = []
        for page in reader.pages:
            try:
                text_parts.append(page.extract_text() or "")
            except Exception:
                continue
    except Exception as exc:
        if isinstance(exc, PDFParseError):
            raise
        raise PDFParseError("The uploaded PDF is corrupted or cannot be read.") from exc

    text = "\n".join(text_parts)
    text = "\n".join(
        " ".join(line.split())
        for line in text.splitlines()
        if line.strip()
    ).strip()
    if len(text) < 40:
        raise PDFParseError(
            "No readable text was found. Please upload a text-based PDF instead of a scanned image."
        )
    return text
