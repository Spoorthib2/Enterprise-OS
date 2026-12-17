from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class PdfExtractionError(Exception):
    """Raised when a PDF cannot be read for text extraction."""


@dataclass(frozen=True)
class ExtractedPdfText:
    """Text extracted from a PDF without persisting it outside the request."""

    page_count: int
    text: str


def extract_pdf_text(pdf_content: bytes) -> ExtractedPdfText:
    """Extract text from every page of an in-memory PDF."""
    try:
        reader = PdfReader(BytesIO(pdf_content))
        page_text = [page.extract_text() or "" for page in reader.pages]
    except (PdfReadError, OSError, ValueError) as error:
        raise PdfExtractionError("The uploaded file could not be read as a PDF.") from error

    return ExtractedPdfText(page_count=len(reader.pages), text="\n\n".join(page_text))
