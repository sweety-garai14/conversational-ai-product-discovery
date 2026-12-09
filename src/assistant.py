
from src.nlp import extract_requirements
from src.conversation import (
    create_initial_state,
    update_state,
    get_missing_fields
)
from src.validator import validate_requirements
from src.product_search import search_products
from src.embeddings import rank_products
from src.shortlist import add_to_shortlist


def identify_product(user_message, state):
    """
    Identify a product from the most recent search results
    using its position or product name.
    """

    last_results = state.get("last_results", [])

    if not last_results:
        return None

    message = user_message.lower().strip()

    # Identify products by position.
    positions = {
        "first": 0,
        "1st": 0,
        "second": 1,
        "2nd": 1,
        "third": 2,
        "3rd": 2,
        "fourth": 3,
        "4th": 3,
        "fifth": 4,
        "5th": 4
    }

    for word, index in positions.items():
        if word in message and index < len(last_results):
            return last_results[index]

    # Identify products by their exact name.
    for product in last_results:
        product_name = product["name"].lower()

        if product_name in message:
            return product

    return None


def is_product_selection_request(user_message, state):
    """
    Check whether the user is selecting a product
    from the most recent search results.
    """

    message = user_message.lower().strip()

    # Do not treat a save request as a selection request.
    if is_save_request(user_message):
        return False

    selection_phrases = [
        "select ",
        "choose ",
        "i choose ",
        "i want the ",
        "i want to select ",
        "i'll take ",
        "i will take ",
        "the first product",
        "the second product",
        "the third product",
        "the fourth product",
        "the fifth product",
        "first one",
        "second one",
        "third one",
        "fourth one",
        "fifth one"
    ]

    if any(phrase in message for phrase in selection_phrases):
        return True

    # Also recognise a product name from recent results.
    for product in state.get("last_results", []):
        if product["name"].lower() in message:
            return True

    return False


def handle_confirmation(user_message, state):
    """
    Handle the user's response to a pending shortlist action.
    """

    if not state.get("awaiting_confirmation"):
        return None

    message = user_message.strip().lower()

    # User confirms the action.
    if message in ["yes", "yes please", "confirm", "save it", "do it"]:

        product = state.get("pending_action")

        if not product:
            state["awaiting_confirmation"] = False

            return {
                "state": state,
                "response": "There is no product waiting to be saved.",
                "products": []
            }

        result = add_to_shortlist(product)

        state["pending_action"] = None
        state["selected_product"] = None
        state["awaiting_confirmation"] = False

        return {
            "state": state,
            "response": result["message"],
            "products": []
        }

    # User cancels the action.
    if message in [
        "no",
        "no thanks",
        "cancel",
        "don't save",
        "do not save"
    ]:

        state["pending_action"] = None
        state["awaiting_confirmation"] = False

        return {
            "state": state,
            "response": "Okay, I haven't saved the product.",
            "products": []
        }

    # The assistant is still waiting for a clear answer.
    return {
        "state": state,
        "response": "Please confirm: should I save this product? Reply yes or no.",
        "products": []
    }


def is_save_request(user_message):
    """
    Check whether the user wants to save a product.
    """

    message = user_message.lower()

    save_keywords = [
        "save",
        "add to my shortlist",
        "add to shortlist",
        "shortlist"
    ]

    return any(keyword in message for keyword in save_keywords)


def process_message(user_message, state=None):
    """
    Process one user message and return the updated
    conversation state and assistant response.
    """

    if state is None:
        state = create_initial_state()

    # Step 1: Handle pending shortlist confirmation.
    confirmation_result = handle_confirmation(user_message, state)

    if confirmation_result is not None:
        return confirmation_result

    # Step 2: Handle product selection.
    if is_product_selection_request(user_message, state):

        product = identify_product(user_message, state)

        if product is None:
            return {
                "state": state,
                "response": (
                    "I couldn't identify that product. "
                    "Please select a product from the recent results "
                    "by name or position."
                ),
                "products": []
            }

        state["selected_product"] = product

        return {
            "state": state,
            "response": (
                f"You selected **{product['name']}** "
                f"(₹{product['price']}). "
                "If you want to save it, say 'Add it to my shortlist'."
            ),
            "products": []
        }

    # Step 3: Handle shortlist save requests.
    if is_save_request(user_message):

        # First use the previously selected product.
        product = state.get("selected_product")

        # If no product was selected, try identifying one
        # directly from the latest search results.
        if product is None:
            product = identify_product(user_message, state)

        if product is None:
            return {
                "state": state,
                "response": (
                    "I couldn't identify that product from the recent results. "
                    "Please mention its name or position, such as "
                    "'Save the first product'."
                ),
                "products": []
            }

        state["pending_action"] = product
        state["awaiting_confirmation"] = True

        return {
            "state": state,
            "response": (
                f"Would you like me to add **{product['name']}** "
                f"(₹{product['price']}) to your shortlist? "
                "Please confirm by replying yes or no."
            ),
            "products": []
        }

    # Step 4: Extract requirements.
    extracted = extract_requirements(user_message)

    # Step 5: Validate newly extracted requirements.
    errors = validate_requirements(extracted)

    if errors:
        return {
            "state": state,
            "response": (
                "I found some invalid requirements:\n"
                + "\n".join(errors)
            ),
            "products": []
        }

    # Step 6: Preserve the original semantic intent.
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

    # Step 7: Handle category changes.
    old_category = state.get("category")
    new_category = extracted.get("category")

    if (
        new_category
        and old_category
        and new_category != old_category
    ):
        # Clear specifications belonging to the old category.
        state["ram_gb"] = None
        state["storage_gb"] = None

        # Clear old category-specific feature requirements.
        state["features"] = []

    # Update conversation state.
    state = update_state(state, extracted)

    # Step 8: Ask for missing information.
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

    # Step 9: Search using mandatory constraints.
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

    # Step 10: Rank filtered products semantically.
    query = state.get("semantic_query") or state["category"]

    ranked_products = rank_products(
        query,
        products,
        top_k=5
    )

    # Remember the products shown to the user.
    state["last_results"] = ranked_products

    # Step 11: Generate the response.
    response = f"I found {len(ranked_products)} matching products."

    return {
        "state": state,
        "response": response,
        "products": ranked_products
    }
