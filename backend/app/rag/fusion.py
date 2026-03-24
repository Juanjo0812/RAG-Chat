from typing import Any


def reciprocal_rank_fusion(
    lexical_results: list[dict[str, Any]],
    vector_results: list[dict[str, Any]],
    *,
    k: int = 60,
) -> list[dict[str, Any]]:
    fused: dict[str, dict[str, Any]] = {}
    for rank, item in enumerate(lexical_results, start=1):
        chunk_id = item["chunk_id"]
        current = fused.setdefault(chunk_id, {**item, "lexical_score": item.get("lexical_score", 0.0)})
        current["rrf_score"] = current.get("rrf_score", 0.0) + (1.0 / (rank + k))
        current["lexical_score"] = max(current.get("lexical_score", 0.0), item.get("lexical_score", 0.0))
    for rank, item in enumerate(vector_results, start=1):
        chunk_id = item["chunk_id"]
        current = fused.setdefault(chunk_id, {**item, "vector_score": item.get("vector_score", 0.0)})
        current["rrf_score"] = current.get("rrf_score", 0.0) + (1.0 / (rank + k))
        current["vector_score"] = max(current.get("vector_score", 0.0), item.get("vector_score", 0.0))
    return sorted(fused.values(), key=lambda item: item.get("rrf_score", 0.0), reverse=True)
