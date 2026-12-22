import unittest

from services.pdf_parser import PDFParseError, extract_text


class PDFParserTests(unittest.TestCase):
    def test_empty_pdf_is_rejected(self) -> None:
        with self.assertRaisesRegex(PDFParseError, "empty"):
            extract_text(b"")

    def test_non_pdf_is_rejected(self) -> None:
        with self.assertRaisesRegex(PDFParseError, "not a valid PDF"):
            extract_text(b"This is a text document")

    def test_corrupted_pdf_is_rejected(self) -> None:
        with self.assertRaisesRegex(PDFParseError, "corrupted|cannot be read"):
            extract_text(b"%PDF-1.4\nthis is not a complete pdf")


if __name__ == "__main__":
    unittest.main()
