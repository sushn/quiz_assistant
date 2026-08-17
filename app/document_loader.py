"""
Extracts plain text from a study document.

Supports PDF, DOCX, TXT, and MD out of the box using lightweight,
pure-Python libraries (pypdf, docx2txt) -- no external services, no
vector databases, nothing beyond reading the file itself.
"""
from pathlib import Path


def load_text(file_path: str) -> str:
    """Read a document from disk and return its plain text content."""
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        text = _load_pdf(path)
    elif suffix == ".docx":
        text = _load_docx(path)
    elif suffix in (".txt", ".md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
    else:
        raise ValueError(
            f"Unsupported file type '{suffix}'. Please use PDF, DOCX, TXT, or MD."
        )

    text = text.strip()
    if not text:
        raise ValueError(
            "No extractable text was found in this document. "
            "It may be a scanned/image-only PDF or an empty file."
        )
    return text


def _load_pdf(path: Path) -> str:
    # pdfplumber preserves inter-word spacing much more reliably than pypdf
    # for PDFs whose fonts don't encode explicit space characters.
    import pdfplumber

    with pdfplumber.open(str(path)) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n".join(pages)


def _load_docx(path: Path) -> str:
    import docx2txt

    return docx2txt.process(str(path)) or ""
