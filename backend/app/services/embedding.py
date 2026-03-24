import logging

import httpx

from app.core.config import Settings


logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @property
    def enabled(self) -> bool:
        return bool(self.settings.voyage_api_key)

    def embed_texts(self, texts: list[str]) -> list[list[float] | None]:
        if not texts:
            return []
        if not self.enabled:
            return [None for _ in texts]
        try:
            response = httpx.post(
                f"{self.settings.voyage_base_url}/embeddings",
                headers={
                    "Authorization": f"Bearer {self.settings.voyage_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "input": texts,
                    "model": self.settings.voyage_embedding_model,
                },
                timeout=30.0,
            )
            response.raise_for_status()
            payload = response.json()
            items = sorted(payload.get("data", []), key=lambda item: item.get("index", 0))
            return [item.get("embedding") for item in items]
        except httpx.HTTPError as exc:
            logger.warning("voyage_embeddings_fallback error=%s", exc)
            return [None for _ in texts]

    def embed_query(self, text: str) -> list[float] | None:
        vectors = self.embed_texts([text])
        return vectors[0] if vectors else None
