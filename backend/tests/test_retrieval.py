import unittest
from datetime import datetime, timezone

from app.models.schemas import StoredChunk
from app.rag.retrieval import lexical_search, tokenize


def make_chunk(chunk_id: str, text: str, *, page: int) -> StoredChunk:
    return StoredChunk(
        id=chunk_id,
        document_id="doc-1",
        file_name="guide.pdf",
        page=page,
        text=text,
        snippet=text[:120],
        created_at=datetime.now(timezone.utc),
    )


class RetrievalTests(unittest.TestCase):
    def test_tokenize_preserves_prompt_numbers(self) -> None:
        tokens = tokenize("prompt #5 05 refactoring")
        self.assertIn("5", tokens)
        self.assertIn("05", tokens)
        self.assertIn("refactoring", tokens)

    def test_lexical_search_prioritizes_matching_numbered_prompt(self) -> None:
        chunks = [
            make_chunk("overview", "MAPA DE LA GUIA El Optimizador Refactoring 05 El Escudo Testing 06", page=2),
            make_chunk("prompt-5", "E l O p t i m i z a d o r F a s e : R e f a c t o r i n g 0 5 Codigo limpio.", page=7),
            make_chunk("prompt-6", "E l E s c u d o F a s e : T e s t i n g 0 6 Suite de tests.", page=8),
        ]

        results = lexical_search("¿cual es el prompt #5?", chunks, limit=3)

        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0]["chunk_id"], "prompt-5")
        self.assertEqual(results[0]["prompt_id"], 5)
        self.assertEqual(results[0]["section_type"], "detail")

    def test_lexical_search_boosts_refactoring_prompt(self) -> None:
        chunks = [
            make_chunk("overview", "MAPA DE LA GUIA El Optimizador Refactoring 05 El Escudo Testing 06", page=2),
            make_chunk("prompt-5", "El Optimizador Fase: Refactoring y Rendimiento 05 Clean code y rendimiento.", page=7),
            make_chunk("prompt-6", "El Escudo Fase: Testing y Cobertura 06 Casos borde.", page=8),
        ]

        results = lexical_search("prompt de refactoring", chunks, limit=3)

        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0]["prompt_id"], 5)
        self.assertNotEqual(results[0]["chunk_id"], "prompt-6")


if __name__ == "__main__":
    unittest.main()
