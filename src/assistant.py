
from src.nlp import extract_requirements
from src.conversation import (
    create_initial_state,
    update_state,
    get_missing_fields
)
from src.validator import validate_requirements
from src.product_search import search_products
from src.embeddings import rank_products


def process_message(user_message, state=None):
    """
    Process one user message and return the updated
    conversation state and assistant response.
    """

    if state is None:
        state = create_initial_state()

    # Step 1: Extract requirements
    extracted = extract_requirements(user_message)

    # Step 2: Validate newly extracted requirements
    errors = validate_requirements(extracted)

    if errors:
        return {
            "state": state,
            "response": "I found some invalid requirements:\n"
                        + "\n".join(errors),
            "products": []
        }

    # Step 3: Preserve the original semantic intent.
    # Update it when the user provides a new product intent.
    intent_fields = [
        extracted.get("category"),
        extracted.get("use_case"),
        " ".join(extracted.get("features", []))
    ]

    semantic_query = state.get("semantic_query")

    if any(intent_fields):
        semantic_query = " ".join(
            str(value) for value in intent_fields if value
        )

    extracted["semantic_query"] = semantic_query

    # Step 4: Handle category changes
    old_category = state.get("category")
    new_category = extracted.get("category")
    
    if (
        new_category
        and old_category
        and new_category != old_category
    ):
        # Clear specifications that belong to the old category
        state["ram_gb"] = None
        state["storage_gb"] = None
    
        # Clear old category-specific feature requirements
        state["features"] = []
    
    # Update conversation state
    state = update_state(state, extracted)

    # Step 5: Ask for missing information
    missing = get_missing_fields(state)

    if missing:
        questions = {
            "category": "What type of product are you looking for?",
            "budget": "What is your maximum budget?"
        }

        question = " ".join(
            questions[field] for field in missing
        )

        return {
            "state": state,
            "response": question,
            "products": []
        }

    # Step 6: Search using mandatory constraints
    products = search_products(state)

    if not products:
        return {
            "state": state,
            "response": (
                "I couldn't find products matching all your "
                "requirements. Would you like to relax a constraint?"
            ),
            "products": []
        }

    # Step 7: Rank the filtered products semantically
    query = state.get("semantic_query") or state["category"]

    ranked_products = rank_products(
        query,
        products,
        top_k=5
    )

    # Step 8: Generate a basic response
    response = f"I found {len(ranked_products)} matching products."

    return {
        "state": state,
        "response": response,
        "products": ranked_products
    }
