import unittest
from unittest.mock import patch

from src.embeddings import create_product_text, rank_products


class FakeModel:
    def encode(self, texts, convert_to_numpy, normalize_embeddings):
        self.seen_texts = texts
        # Query is closer to the first product; product vectors are normalized.
        return __import__("numpy").array(
            [[1.0, 0.0], [0.9, 0.1], [0.1, 0.9]]
        )


class EmbeddingTests(unittest.TestCase):
    def test_create_product_text_contains_searchable_fields(self):
        text = create_product_text(
            {
                "name": "Test Phone",
                "category": "smartphone",
                "brand": "TestBrand",
                "description": "A useful phone",
                "specifications": {"camera_mp": 64},
            }
        )
        self.assertIn("Test Phone", text)
        self.assertIn("smartphone", text)
        self.assertIn("64", text)

    def test_rank_products_returns_sorted_copies_and_scores(self):
        products = [
            {"product_id": "first", "name": "First"},
            {"product_id": "second", "name": "Second"},
        ]

        with patch("src.embeddings.load_embedding_model", return_value=FakeModel()):
            ranked = rank_products("query", products, top_k=1)

        self.assertEqual([item["product_id"] for item in ranked], ["first"])
        self.assertAlmostEqual(ranked[0]["similarity_score"], 0.9)
        self.assertNotIn("similarity_score", products[0])

    def test_rank_products_handles_empty_input(self):
        self.assertEqual(rank_products("query", []), [])
        self.assertEqual(rank_products("", [{"name": "Product"}]), [])


if __name__ == "__main__":
    unittest.main()
