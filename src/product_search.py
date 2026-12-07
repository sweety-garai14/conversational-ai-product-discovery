
import json
from pathlib import Path


# Locate the catalog relative to the project root.
CATALOG_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "products.json"
)


def load_products():
    """Load products from the JSON catalog."""

    with open(CATALOG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def matches_feature(product, feature):
    """Check whether a product satisfies a requested feature."""

    specs = product.get("specifications", {})

    if feature == "noise_cancellation":
        return specs.get("anc") is True

    if feature == "good_camera":
        return specs.get("camera_mp", 0) >= 50

    if feature == "long_battery":
        return (
            specs.get("battery_hours", 0) >= 10
            or specs.get("battery_mah", 0) >= 5000
            or specs.get("battery_days", 0) >= 7
        )

    if feature == "gps":
        return specs.get("gps") is True

    if feature == "water_resistance":
        value = specs.get("water_resistance")
        return bool(value) and str(value).lower() not in {
            "false", "none", "no"
        }

    return False


def search_products(requirements, products=None):
    """
    Filter products using mandatory requirements.

    Products must satisfy every supplied constraint.
    Results are sorted by price, lowest first.
    """

    if products is None:
        products = load_products()

    category = requirements.get("category")
    budget = requirements.get("budget")
    min_ram = requirements.get("ram_gb")
    min_storage = requirements.get("storage_gb")
    features = requirements.get("features", [])

    # Category is required before searching.
    if not category:
        return []

    matching_products = []

    for product in products:

        # Category filter
        if product.get("category") != category:
            continue

        # Convert price to a number if stored as text.
        price = float(product.get("price", 0))

        # Budget filter
        if budget is not None and price > budget:
            continue

        specs = product.get("specifications", {})

        # RAM filter
        if min_ram is not None:
            if specs.get("ram_gb", 0) < min_ram:
                continue

        # Storage filter
        if min_storage is not None:
            if specs.get("storage_gb", 0) < min_storage:
                continue

        # Must-have feature filters
        if not all(
            matches_feature(product, feature)
            for feature in features
        ):
            continue

        matching_products.append(product)

    # Sort affordable matches by price.
    matching_products.sort(
        key=lambda product: float(product.get("price", 0))
    )

    return matching_products
