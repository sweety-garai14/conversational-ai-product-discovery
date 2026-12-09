
import re


CATEGORY_KEYWORDS = {
    "laptop": ["laptop", "notebook"],
    "smartphone": ["smartphone", "phone", "mobile"],
    "headphones": ["headphones", "headphone", "earbuds", "earphones"],
    "tablet": ["tablet", "ipad"],
    "smartwatch": ["smartwatch", "smart watch", "fitness watch"]
}


def extract_category(text):
    """Identify the product category mentioned by the user."""
    text = text.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if re.search(r"\b" + re.escape(keyword) + r"\b", text):
                return category

    return None


def convert_amount(value, suffix=None):
    """Convert budget values such as 65k or 1.5 lakh into rupees."""
    amount = float(value)

    if suffix:
        suffix = suffix.lower()

        if suffix == "k":
            amount *= 1000
        elif suffix in ("lakh", "lac", "l"):
            amount *= 100000

    return int(amount)



def extract_budget(text):
    # Accept a standalone amount when the user provides only a number.
    standalone_amount = re.fullmatch(
        r"\s*[₹]?\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*",
        text
    )

    if standalone_amount:
        return int(float(standalone_amount.group(1).replace(",", "")))
    """Extract an upper budget from common natural-language formats."""
    text = text.lower().replace(",", "")

    # Handle budget corrections and direct budget declarations.
    correction_pattern = (
        r"(?:increase|raise|change|set|update|make)"
        r"(?:\s+my)?\s+budget\s+(?:to|at|of)\s*"
        r"(?:₹|rs\.?\s*)?"
        r"(\d+(?:\.\d+)?)\s*(k|lakh|lac|l)?"
    )

    declaration_pattern = (
        r"(?:my\s+budget\s+is|budget\s+is)\s*"
        r"(?:₹|rs\.?\s*)?"
        r"(\d+(?:\.\d+)?)\s*(k|lakh|lac|l)?"
    )

    general_pattern = (
        r"(?:under|below|within|upto|up to|budget(?:\s+of)?|"
        r"maximum(?:\s+of)?|less than)\s*"
        r"(?:₹|rs\.?\s*)?"
        r"(\d+(?:\.\d+)?)\s*(k|lakh|lac|l)?"
    )

    for pattern in [
        correction_pattern,
        declaration_pattern,
        general_pattern
    ]:
        match = re.search(pattern, text)

        if match:
            return convert_amount(match.group(1), match.group(2))

    return None


def extract_ram(text):
    """Extract RAM in GB."""
    text = text.lower()

    patterns = [
        r"(\d+)\s*gb\s*ram\b",
        r"ram\s*(?:of|at least|minimum)?\s*(\d+)\s*gb\b"
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return int(match.group(1))

    return None


def extract_storage(text):
    """Extract storage capacity in GB."""
    text = text.lower()

    patterns = [
        r"(\d+(?:\.\d+)?)\s*tb\s*(?:ssd|storage|memory)?",
        r"(\d+)\s*gb\s*(?:ssd|storage|internal storage)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            value = float(match.group(1))

            if "tb" in match.group(0):
                value *= 1024

            return int(value)

    return None


def extract_features(text):
    """Identify selected product features."""
    text = text.lower()
    features = []

    feature_keywords = {
        "noise_cancellation": [
            "noise cancellation",
            "noise cancelling",
            "noise canceling",
            "anc"
        ],
        "good_camera": [
            "good camera",
            "best camera",
            "camera quality",
            "photography"
        ],
        "long_battery": [
            "long battery",
            "good battery life",
            "long battery life"
        ],
        "gps": ["gps"],
        "water_resistance": [
            "water resistant",
            "water resistance",
            "waterproof"
        ]
    }

    for feature, keywords in feature_keywords.items():
        if any(keyword in text for keyword in keywords):
            features.append(feature)

    return features


def extract_use_case(text):
    """Identify the user's intended usage."""
    text = text.lower()

    use_cases = {
        "programming": ["programming", "coding", "software development"],
        "gaming": ["gaming", "games", "playing games"],
        "photography": ["photography", "taking photos"],
        "studying": ["studying", "online classes", "student"],
        "office_work": ["office work", "work from home", "professional work"],
        "travel": ["travelling", "traveling", "commuting", "travel"]
    }

    for use_case, keywords in use_cases.items():
        if any(keyword in text for keyword in keywords):
            return use_case

    return None


def extract_requirements(user_text):
    """
    Extract structured product requirements from a user message.
    This function does not search products or manage conversation state.
    """
    return {
        "category": extract_category(user_text),
        "budget": extract_budget(user_text),
        "ram_gb": extract_ram(user_text),
        "storage_gb": extract_storage(user_text),
        "features": extract_features(user_text),
        "use_case": extract_use_case(user_text)
    }
