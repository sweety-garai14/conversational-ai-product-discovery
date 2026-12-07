
import json
from pathlib import Path


SHORTLIST_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "shortlist.json"
)


def load_shortlist():
    """Load saved products from the shortlist."""

    if not SHORTLIST_PATH.exists():
        return []

    with open(SHORTLIST_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def add_to_shortlist(product):
    """Save a product to the shortlist."""

    saved_products = load_shortlist()

    product_id = product.get("product_id")

    if not product_id:
        return {
            "success": False,
            "message": "Product ID is missing."
        }

    # Prevent duplicate entries
    existing_ids = {
        item.get("product_id")
        for item in saved_products
    }

    if product_id in existing_ids:
        return {
            "success": False,
            "message": "This product is already in your shortlist."
        }

    saved_products.append(product)

    SHORTLIST_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(SHORTLIST_PATH, "w", encoding="utf-8") as file:
        json.dump(saved_products, file, indent=4)

    return {
        "success": True,
        "message": f"{product['name']} was added to your shortlist.",
        "product": product
    }


def get_shortlist():
    """Return all saved products."""

    return load_shortlist()
