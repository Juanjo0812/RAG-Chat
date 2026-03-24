import logging

import httpx

from app.core.config import Settings


logger = logging.getLogger(__name__)


class RerankService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @property
    def enabled(self) -> bool:
        return bool(self.settings.voyage_api_key)

    def rerank(self, query: str, items: list[dict], limit: int) -> list[dict]:
        if not items:
            return []
        if not self.enabled:
            return items[:limit]

        try:
            response = httpx.post(
                f"{self.settings.voyage_base_url}/rerank",
                headers={
                    "Authorization": f"Bearer {self.settings.voyage_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.settings.voyage_rerank_model,
                    "query": query,
                    "documents": [item["text"] for item in items],
                    "top_k": min(limit, len(items)),
                },
                timeout=30.0,
            )
            response.raise_for_status()
            payload = response.json()
            ranked: list[dict] = []
            for result in payload.get("data", []):
                index = result.get("index", 0)
                item = {**items[index]}
                item["rerank_score"] = result.get("relevance_score", 0.0)
                ranked.append(item)
            return ranked or items[:limit]
        except httpx.HTTPError as exc:
            logger.warning("voyage_rerank_fallback error=%s", exc)
            return items[:limit]
