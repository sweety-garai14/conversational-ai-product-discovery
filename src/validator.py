
SUPPORTED_CATEGORIES = {
    "laptop",
    "smartphone",
    "headphones",
    "tablet",
    "smartwatch"
}

SUPPORTED_FEATURES = {
    "noise_cancellation",
    "good_camera",
    "long_battery",
    "gps",
    "water_resistance"
}

SUPPORTED_USE_CASES = {
    "programming",
    "gaming",
    "photography",
    "studying",
    "office_work",
    "travel"
}


def validate_requirements(requirements):
    """
    Validate extracted product requirements.

    Returns a list of validation errors.
    An empty list means the requirements are valid.
    """

    errors = []

    category = requirements.get("category")
    budget = requirements.get("budget")
    ram = requirements.get("ram_gb")
    storage = requirements.get("storage_gb")
    features = requirements.get("features", [])
    use_case = requirements.get("use_case")

    # Validate category
    if category is not None and category not in SUPPORTED_CATEGORIES:
        errors.append(
            f"Unsupported category: {category}"
        )

    # Validate budget
    if budget is not None and budget <= 0:
        errors.append(
            "Budget must be greater than zero."
        )

    # Validate RAM
    if ram is not None and ram <= 0:
        errors.append(
            "RAM must be greater than zero."
        )

    # Validate storage
    if storage is not None and storage <= 0:
        errors.append(
            "Storage must be greater than zero."
        )

    # Validate features
    invalid_features = set(features) - SUPPORTED_FEATURES

    if invalid_features:
        errors.append(
            f"Unsupported features: {', '.join(sorted(invalid_features))}"
        )

    # Validate use case
    if use_case is not None and use_case not in SUPPORTED_USE_CASES:
        errors.append(
            f"Unsupported use case: {use_case}"
        )

    return errors
