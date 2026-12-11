import unittest

from src.conversation import (
    create_initial_state,
    get_missing_fields,
    reset_state,
    update_state,
)
from src.product_search import matches_feature, search_products


PRODUCTS = [
    {
        "product_id": "laptop-1",
        "name": "CodeBook Pro",
        "category": "laptop",
        "price": 60000,
        "specifications": {
            "ram_gb": 16,
            "storage_gb": 512,
            "battery_hours": 12,
        },
    },
    {
        "product_id": "laptop-2",
        "name": "Budget Book",
        "category": "laptop",
        "price": 45000,
        "specifications": {"ram_gb": 8, "storage_gb": 256},
    },
    {
        "product_id": "phone-1",
        "name": "Camera Phone",
        "category": "smartphone",
        "price": 55000,
        "specifications": {"camera_mp": 64, "gps": True},
    },
]


class ConversationAndSearchTests(unittest.TestCase):
    def test_initial_state_and_missing_fields(self):
        state = create_initial_state()
        self.assertEqual(get_missing_fields(state), ["category", "budget"])

    def test_update_state_preserves_details_and_deduplicates_features(self):
        state = create_initial_state()
        state["features"] = ["gps"]
        state["last_results"] = PRODUCTS
        state["selected_product"] = PRODUCTS[0]
        state["awaiting_confirmation"] = True

        updated = update_state(
            state,
            {"budget": 80000, "features": ["gps", "long_battery"]},
        )

        self.assertEqual(updated["budget"], 80000)
        self.assertCountEqual(updated["features"], ["gps", "long_battery"])
        self.assertEqual(updated["last_results"], [])
        self.assertIsNone(updated["selected_product"])
        self.assertFalse(updated["awaiting_confirmation"])

    def test_reset_state_discards_previous_state(self):
        state = create_initial_state()
        state["category"] = "laptop"
        self.assertEqual(reset_state(state), create_initial_state())

    def test_search_requires_category_and_applies_all_constraints(self):
        self.assertEqual(search_products({"budget": 100000}, PRODUCTS), [])

        matches = search_products(
            {
                "category": "laptop",
                "budget": 65000,
                "ram_gb": 16,
                "storage_gb": 512,
                "features": ["long_battery"],
            },
            PRODUCTS,
        )

        self.assertEqual([item["product_id"] for item in matches], ["laptop-1"])

    def test_search_sorts_by_price_and_feature_matching(self):
        matches = search_products({"category": "laptop"}, PRODUCTS)
        self.assertEqual(
            [item["product_id"] for item in matches], ["laptop-2", "laptop-1"]
        )
        self.assertTrue(matches_feature(PRODUCTS[0], "long_battery"))
        self.assertTrue(matches_feature(PRODUCTS[2], "good_camera"))
        self.assertFalse(matches_feature(PRODUCTS[1], "gps"))


if __name__ == "__main__":
    unittest.main()
