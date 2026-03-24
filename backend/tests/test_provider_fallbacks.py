import unittest
from unittest.mock import patch

import httpx

from app.core.config import Settings
from app.services.embedding import EmbeddingService
from app.services.rerank import RerankService


def http_error(url: str) -> httpx.HTTPStatusError:
    request = httpx.Request("POST", url)
    response = httpx.Response(429, request=request)
    return httpx.HTTPStatusError("rate limited", request=request, response=response)


class ProviderFallbackTests(unittest.TestCase):
    def test_embedding_service_falls_back_on_http_error(self) -> None:
        service = EmbeddingService(Settings(voyage_api_key="test-key"))
        with patch("app.services.embedding.httpx.post", side_effect=http_error("https://api.voyageai.com/v1/embeddings")):
            vectors = service.embed_texts(["hello"])
        self.assertEqual(vectors, [None])

    def test_rerank_service_falls_back_on_http_error(self) -> None:
        service = RerankService(Settings(voyage_api_key="test-key"))
        items = [{"text": "chunk-a", "chunk_id": "a"}, {"text": "chunk-b", "chunk_id": "b"}]
        with patch("app.services.rerank.httpx.post", side_effect=http_error("https://api.voyageai.com/v1/rerank")):
            reranked = service.rerank("query", items, 1)
        self.assertEqual(reranked, items[:1])


if __name__ == "__main__":
    unittest.main()
