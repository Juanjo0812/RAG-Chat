import math
import re
from collections import Counter

from app.models.schemas import Citation, RetrievedChunk, StoredChunk
from app.rag.fusion import reciprocal_rank_fusion
from app.rag.text import detect_prompt_reference, infer_section_metadata, normalize_for_match, prompt_aliases


TOKEN_PATTERN = re.compile(r"#\d+|\b\d+\b|[A-Za-zÁÉÍÓÚÑáéíóúñ0-9]{1,}")


def tokenize(text: str) -> list[str]:
    normalized = normalize_for_match(text)
    tokens: list[str] = []
    for token in TOKEN_PATTERN.findall(normalized):
        lowered = token.lower()
        tokens.append(lowered)
        numeric = lowered.lstrip("#")
        if numeric.isdigit():
            tokens.append(str(int(numeric)))
    return tokens


def infer_chunk_metadata(chunk: StoredChunk) -> tuple[int | None, str | None, str | None]:
    prompt_id, prompt_title, section_type = infer_section_metadata(chunk.text)
    return (
        chunk.prompt_id if chunk.prompt_id is not None else prompt_id,
        chunk.prompt_title or prompt_title,
        chunk.section_type or section_type,
    )


def prepare_chunk_result(chunk: StoredChunk) -> dict:
    prompt_id, prompt_title, section_type = infer_chunk_metadata(chunk)
    return {
        "chunk_id": chunk.id,
        "document_id": chunk.document_id,
        "file_name": chunk.file_name,
        "page": chunk.page,
        "snippet": chunk.snippet,
        "text": chunk.text,
        "prompt_id": prompt_id,
        "prompt_title": prompt_title,
        "section_type": section_type,
        "lexical_score": 0.0,
        "vector_score": 0.0,
        "rrf_score": 0.0,
        "rerank_score": 0.0,
    }


def select_candidate_chunks(chunks: list[StoredChunk], query_prompt_id: int | None) -> list[StoredChunk]:
    if query_prompt_id is None:
        return chunks

    detail_matches = []
    metadata_matches = []
    for chunk in chunks:
        prompt_id, _, section_type = infer_chunk_metadata(chunk)
        if prompt_id != query_prompt_id:
            continue
        metadata_matches.append(chunk)
        if section_type == "detail":
            detail_matches.append(chunk)
    if detail_matches:
        return detail_matches

    if metadata_matches:
        return metadata_matches

    return chunks


def metadata_boost(query: str, chunk: StoredChunk, query_prompt_id: int | None) -> float:
    prompt_id, prompt_title, section_type = infer_chunk_metadata(chunk)
    boost = 0.0
    normalized_query = normalize_for_match(query)

    if query_prompt_id is not None and prompt_id == query_prompt_id:
        boost += 0.35
        if section_type == "detail":
            boost += 0.2
    elif query_prompt_id is not None and prompt_id is not None and prompt_id != query_prompt_id:
        boost -= 0.15

    if section_type == "overview":
        boost -= 0.2

    for alias in prompt_aliases(prompt_id, prompt_title):
        if alias and alias in normalized_query:
            boost += 0.05
            if section_type == "detail":
                boost += 0.1

    return boost


def lexical_search(query: str, chunks: list[StoredChunk], limit: int) -> list[dict]:
    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    query_prompt_id = detect_prompt_reference(query)
    candidates = select_candidate_chunks(chunks, query_prompt_id)
    query_counter = Counter(query_tokens)
    results: list[dict] = []

    for chunk in candidates:
        chunk_tokens = tokenize(chunk.text)
        if not chunk_tokens:
            continue
        chunk_counter = Counter(chunk_tokens)
        overlap = sum(min(query_counter[token], chunk_counter[token]) for token in query_counter)
        if overlap == 0 and query_prompt_id is None:
            continue

        score = overlap / math.sqrt(max(1, len(query_tokens) * len(chunk_tokens)))
        score += metadata_boost(query, chunk, query_prompt_id)
        if score <= 0:
            continue

        item = prepare_chunk_result(chunk)
        item["lexical_score"] = round(score, 6)
        results.append(item)

    return sorted(results, key=lambda item: item["lexical_score"], reverse=True)[:limit]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    numerator = sum(x * y for x, y in zip(a, b))
    a_norm = math.sqrt(sum(x * x for x in a))
    b_norm = math.sqrt(sum(y * y for y in b))
    if a_norm == 0 or b_norm == 0:
        return 0.0
    return numerator / (a_norm * b_norm)


def vector_search(query: str, query_embedding: list[float] | None, chunks: list[StoredChunk], limit: int) -> list[dict]:
    if not query_embedding:
        return []

    query_prompt_id = detect_prompt_reference(query)
    candidates = select_candidate_chunks(chunks, query_prompt_id)
    results: list[dict] = []
    for chunk in candidates:
        if not chunk.embedding:
            continue
        score = cosine_similarity(query_embedding, chunk.embedding) + metadata_boost(query, chunk, query_prompt_id)
        if score <= 0:
            continue
        item = prepare_chunk_result(chunk)
        item["vector_score"] = round(score, 6)
        results.append(item)
    return sorted(results, key=lambda item: item["vector_score"], reverse=True)[:limit]


def support_level(results: list[dict]) -> str:
    if not results:
        return "not_supported"
    first = results[0]
    max_score = max(first.get("rerank_score", 0.0), first.get("rrf_score", 0.0), first.get("lexical_score", 0.0))
    if max_score >= 0.25:
        return "supported"
    if max_score >= 0.1:
        return "partial"
    return "not_supported"


def build_retrieval_debug(items: list[dict]) -> list[RetrievedChunk]:
    return [
        RetrievedChunk(
            chunk_id=item["chunk_id"],
            document_id=item["document_id"],
            file_name=item["file_name"],
            page=item.get("page"),
            snippet=item["snippet"],
            prompt_id=item.get("prompt_id"),
            prompt_title=item.get("prompt_title"),
            section_type=item.get("section_type"),
            lexical_score=item.get("lexical_score", 0.0),
            vector_score=item.get("vector_score", 0.0),
            rrf_score=item.get("rrf_score", 0.0),
            rerank_score=item.get("rerank_score", 0.0),
        )
        for item in items
    ]


def build_citations(items: list[dict]) -> list[Citation]:
    return [
        Citation(
            source_number=index,
            document_id=item["document_id"],
            chunk_id=item["chunk_id"],
            file_name=item["file_name"],
            page=item.get("page"),
            snippet=item["snippet"],
            prompt_id=item.get("prompt_id"),
            prompt_title=item.get("prompt_title"),
            section_type=item.get("section_type"),
        )
        for index, item in enumerate(items, start=1)
    ]


def hybrid_search(
    *,
    query: str,
    chunks: list[StoredChunk],
    limit: int,
    rrf_k: int,
    query_embedding: list[float] | None = None,
) -> tuple[list[dict], list[dict], list[dict]]:
    lexical_results = lexical_search(query, chunks, limit)
    vector_results = vector_search(query, query_embedding, chunks, limit)
    fused_results = reciprocal_rank_fusion(lexical_results, vector_results, k=rrf_k)
    return lexical_results, vector_results, fused_results[:limit]
