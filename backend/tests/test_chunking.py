import unittest

from app.rag.chunking import chunk_page_text, chunk_sections
from app.rag.text import clean_pdf_text, infer_section_metadata


class ChunkingTests(unittest.TestCase):
    def test_chunk_page_text_respects_overlap(self) -> None:
        text = " ".join(f"token{i}" for i in range(250))
        chunks = chunk_page_text(text, chunk_size=120, chunk_overlap=30)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk) <= 120 for chunk in chunks))

    def test_chunk_sections_preserves_page(self) -> None:
        chunks = chunk_sections([{"page": 3, "text": "A short body of text."}], chunk_size=100, chunk_overlap=10)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["page"], 3)

    def test_clean_pdf_text_fixes_spaced_numbers_and_titles(self) -> None:
        text = "E l O p t i m i z a d o r R e f a c t o r i n g 0 5"
        cleaned = clean_pdf_text(text)
        self.assertIn("El Optimizador", cleaned)
        self.assertIn("05", cleaned)

    def test_infer_section_metadata_detects_overview(self) -> None:
        text = (
            "MAPA DE LA GUIA El Arquitecto 01 El Constructor 02 "
            "El Detective 03 El Critico 04 El Optimizador 05 El Escudo 06 El Narrador 07"
        )
        prompt_id, prompt_title, section_type = infer_section_metadata(text)
        self.assertIsNone(prompt_id)
        self.assertIsNone(prompt_title)
        self.assertEqual(section_type, "overview")

    def test_chunk_sections_extracts_prompt_metadata(self) -> None:
        chunks = chunk_sections(
            [{"page": 7, "clean_text": "El Optimizador Fase: Refactoring y Rendimiento 05 Codigo que funciona."}],
            chunk_size=300,
            chunk_overlap=50,
        )
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["prompt_id"], 5)
        self.assertEqual(chunks[0]["prompt_title"], "El Optimizador")
        self.assertEqual(chunks[0]["section_type"], "detail")


if __name__ == "__main__":
    unittest.main()
