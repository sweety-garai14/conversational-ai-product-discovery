import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.assistant import identify_product, process_message
from src.conversation import create_initial_state
from src.shortlist import add_to_shortlist, get_shortlist


PRODUCTS = [
    {
        "product_id": "laptop-1",
        "name": "CodeBook Pro",
        "price": 60000,
        "category": "laptop",
        "specifications": {"ram_gb": 16, "storage_gb": 512},
    },
    {
        "product_id": "laptop-2",
        "name": "Budget Book",
        "price": 45000,
        "category": "laptop",
        "specifications": {"ram_gb": 8, "storage_gb": 256},
    },
]


class AssistantAndShortlistTests(unittest.TestCase):
    def test_multi_turn_search_selection_and_confirmation(self):
        state = create_initial_state()

        with patch("src.assistant.rank_products", return_value=PRODUCTS):
            result = process_message("I need a laptop", state)
            self.assertIn("maximum budget", result["response"])

            result = process_message("under ₹80,000 with 16GB RAM", result["state"])
            self.assertEqual(result["products"], PRODUCTS)
            self.assertEqual(result["state"]["budget"], 80000)

            result = process_message("I want the first one", result["state"])
            self.assertIn("CodeBook Pro", result["response"])
            self.assertEqual(result["state"]["selected_product"], PRODUCTS[0])

            result = process_message("Add it to my shortlist", result["state"])
            self.assertTrue(result["state"]["awaiting_confirmation"])
            self.assertIn("Please confirm", result["response"])

            result = process_message("no", result["state"])
            self.assertFalse(result["state"]["awaiting_confirmation"])
            self.assertIn("haven't saved", result["response"])

    def test_identify_product_by_position_and_name(self):
        state = {"last_results": PRODUCTS}
        self.assertEqual(identify_product("the 2nd one", state), PRODUCTS[1])
        self.assertEqual(identify_product("save CodeBook Pro", state), PRODUCTS[0])
        self.assertIsNone(identify_product("the ninth one", state))

    def test_shortlist_prevents_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            shortlist_path = Path(directory) / "shortlist.json"
            shortlist_path.write_text("[]", encoding="utf-8")

            with patch("src.shortlist.SHORTLIST_PATH", shortlist_path):
                first = add_to_shortlist(PRODUCTS[0])
                duplicate = add_to_shortlist(PRODUCTS[0])

                self.assertTrue(first["success"])
                self.assertFalse(duplicate["success"])
                self.assertEqual(get_shortlist(), [PRODUCTS[0]])
                self.assertEqual(json.loads(shortlist_path.read_text()), [PRODUCTS[0]])

    def test_shortlist_rejects_product_without_id(self):
        result = add_to_shortlist({"name": "Unnamed"})
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Product ID is missing.")


if __name__ == "__main__":
    unittest.main()
