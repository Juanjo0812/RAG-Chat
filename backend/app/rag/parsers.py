import logging
from pathlib import Path

from app.rag.text import clean_pdf_text, is_low_quality_text


logger = logging.getLogger(__name__)


def _read_text_file(path: Path) -> list[dict[str, str | int | None]]:
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    return [
        {
            "page": None,
            "raw_text": raw_text,
            "text": raw_text,
            "clean_text": raw_text,
            "extractor": "text",
            "low_quality_text": False,
        }
    ]


def _build_pdf_section(*, page_index: int, raw_text: str, extractor: str) -> dict[str, str | int | None]:
    clean_text = clean_pdf_text(raw_text)
    low_quality = is_low_quality_text(clean_text)
    logger.info(
        "pdf_extract page=%s extractor=%s low_quality=%s extract_raw_preview=%r extract_clean_preview=%r",
        page_index,
        extractor,
        low_quality,
        raw_text[:220],
        clean_text[:220],
    )
    if low_quality:
        logger.warning("pdf_extract low_quality_text=true page=%s extractor=%s", page_index, extractor)
    return {
        "page": page_index,
        "raw_text": raw_text,
        "text": clean_text,
        "clean_text": clean_text,
        "extractor": extractor,
        "low_quality_text": low_quality,
    }


def _read_pdf_with_pymupdf(path: Path) -> list[dict[str, str | int | None]]:
    try:
        import fitz
    except ImportError as exc:  # pragma: no cover - dependency edge
        raise RuntimeError("PDF support with PyMuPDF requires 'PyMuPDF'.") from exc

    document = fitz.open(path)
    sections: list[dict[str, str | int | None]] = []
    for page_index, page in enumerate(document, start=1):
        sections.append(_build_pdf_section(page_index=page_index, raw_text=page.get_text("text") or "", extractor="pymupdf"))
    document.close()
    return sections


def _read_pdf_with_pypdf(path: Path) -> list[dict[str, str | int | None]]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - dependency edge
        raise RuntimeError("PDF support requires 'pypdf'.") from exc
    reader = PdfReader(str(path))
    sections: list[dict[str, str | int | None]] = []
    for page_index, page in enumerate(reader.pages, start=1):
        sections.append(_build_pdf_section(page_index=page_index, raw_text=page.extract_text() or "", extractor="pypdf"))
    return sections


def _read_pdf_file(path: Path) -> list[dict[str, str | int | None]]:
    errors: list[str] = []
    for extractor in (_read_pdf_with_pymupdf, _read_pdf_with_pypdf):
        try:
            sections = extractor(path)
            if sections:
                return sections
        except Exception as exc:  # pragma: no cover - integration edge
            errors.append(str(exc))
            logger.warning("pdf_extract_fallback extractor=%s error=%s", extractor.__name__, exc)
    joined_errors = "; ".join(errors) if errors else "unknown PDF extraction error"
    raise RuntimeError(f"Unable to extract PDF text: {joined_errors}")


def _read_docx_file(path: Path) -> list[dict[str, str | int | None]]:
    try:
        from docx import Document
    except ImportError as exc:  # pragma: no cover - dependency edge
        raise RuntimeError("DOCX support requires 'python-docx'.") from exc
    document = Document(str(path))
    text = "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
    return [
        {
            "page": None,
            "raw_text": text,
            "text": text,
            "clean_text": text,
            "extractor": "docx",
            "low_quality_text": False,
        }
    ]


def extract_sections(path: Path) -> list[dict[str, str | int | None]]:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return _read_text_file(path)
    if suffix == ".pdf":
        return _read_pdf_file(path)
    if suffix == ".docx":
        return _read_docx_file(path)
    raise RuntimeError(f"Unsupported file type: {suffix}")
