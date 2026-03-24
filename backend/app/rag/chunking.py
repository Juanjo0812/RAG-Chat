from collections.abc import Iterable

from app.rag.text import infer_section_metadata, normalize_whitespace


def chunk_page_text(
    text: str,
    *,
    chunk_size: int = 900,
    chunk_overlap: int = 150,
) -> list[str]:
    cleaned = normalize_whitespace(text)
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        tentative_end = min(len(cleaned), start + chunk_size)
        end = tentative_end
        if tentative_end < len(cleaned):
            space = cleaned.rfind(" ", start, tentative_end)
            if space > start + int(chunk_size * 0.6):
                end = space
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(cleaned):
            break
        start = max(end - chunk_overlap, start + 1)
    return chunks


def build_chunk_snippet(
    text: str,
    *,
    prompt_id: int | None,
    prompt_title: str | None,
    max_length: int = 240,
) -> str:
    snippet = text[:max_length].strip()
    if prompt_id is None or not prompt_title:
        return snippet
    header = f"{prompt_id:02d} {prompt_title}"
    if snippet.lower().startswith(header.lower()):
        return snippet
    candidate = f"{header} - {snippet}"
    return candidate[:max_length].strip()


def chunk_sections(
    sections: Iterable[dict[str, str | int | bool | None]],
    *,
    chunk_size: int = 900,
    chunk_overlap: int = 150,
) -> list[dict[str, str | int | bool | None]]:
    output: list[dict[str, str | int | bool | None]] = []
    for section in sections:
        page = section.get("page") if isinstance(section, dict) else None
        extractor = str(section.get("extractor", "")) if isinstance(section, dict) else ""
        low_quality_text = bool(section.get("low_quality_text", False)) if isinstance(section, dict) else False
        text = str(section.get("clean_text") or section.get("text") or "") if isinstance(section, dict) else ""
        prompt_id, prompt_title, section_type = infer_section_metadata(text)

        chunks = chunk_page_text(text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        if section_type == "overview" and chunks:
            chunks = [chunks[0]]

        for chunk_text in chunks:
            output.append(
                {
                    "page": page if isinstance(page, int) else None,
                    "text": chunk_text,
                    "snippet": build_chunk_snippet(chunk_text, prompt_id=prompt_id, prompt_title=prompt_title),
                    "prompt_id": prompt_id,
                    "prompt_title": prompt_title,
                    "section_type": section_type,
                    "extractor": extractor or None,
                    "low_quality_text": low_quality_text,
                }
            )
    return output
