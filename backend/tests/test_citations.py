import unittest

from app.rag.retrieval import build_citations


class CitationTests(unittest.TestCase):
    def test_build_citations_keeps_chunk_metadata(self) -> None:
        citations = build_citations(
            [
                {
                    "document_id": "doc-1",
                    "chunk_id": "chunk-1",
                    "file_name": "guide.pdf",
                    "page": 4,
                    "snippet": "Grounded snippet",
                    "prompt_id": 5,
                    "prompt_title": "El Optimizador",
                    "section_type": "detail",
                }
            ]
        )
        self.assertEqual(citations[0].source_number, 1)
        self.assertEqual(citations[0].page, 4)
        self.assertEqual(citations[0].snippet, "Grounded snippet")
        self.assertEqual(citations[0].prompt_id, 5)
        self.assertEqual(citations[0].prompt_title, "El Optimizador")
        self.assertEqual(citations[0].section_type, "detail")


if __name__ == "__main__":
    unittest.main()
