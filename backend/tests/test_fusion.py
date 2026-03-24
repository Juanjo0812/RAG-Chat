import unittest

from app.rag.fusion import reciprocal_rank_fusion


class FusionTests(unittest.TestCase):
    def test_rrf_uses_one_based_ranks(self) -> None:
        lexical = [
            {"chunk_id": "a", "lexical_score": 0.9},
            {"chunk_id": "b", "lexical_score": 0.8},
        ]
        vector = [
            {"chunk_id": "b", "vector_score": 0.9},
            {"chunk_id": "c", "vector_score": 0.8},
        ]
        fused = reciprocal_rank_fusion(lexical, vector, k=60)
        self.assertEqual(fused[0]["chunk_id"], "b")
        self.assertAlmostEqual(fused[0]["rrf_score"], (1 / 62) + (1 / 61))


if __name__ == "__main__":
    unittest.main()
