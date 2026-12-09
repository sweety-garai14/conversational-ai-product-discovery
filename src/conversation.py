
def create_initial_state():
    """
    Create an empty conversation state for a new user session.
    """
    return {
        "category": None,
        "budget": None,
        "ram_gb": None,
        "storage_gb": None,
        "features": [],
        "use_case": None,
        "last_results": [],
        "selected_product": None,
        "pending_action": None,
        "awaiting_confirmation": False,
        "semantic_query": None
    }


def update_state(current_state, new_requirements):
    """
    Update conversation state without losing previously collected details.

    Only values explicitly extracted from the latest message
    will update the existing state.
    """
    updated_state = current_state.copy()

    for key, value in new_requirements.items():

        # Ignore values that were not mentioned in the latest message.
        if value is None:
            continue

        # Update feature requirements without duplicating them.
        if key == "features":
            updated_state[key] = list(set(updated_state[key] + value))

        elif key == "semantic_query":
            updated_state[key] = value

        else:
            updated_state[key] = value

    # New requirements invalidate previously displayed results
    # and any previously selected product.
    updated_state["last_results"] = []
    updated_state["selected_product"] = None

    # A changed requirement invalidates any pending confirmation.
    updated_state["pending_action"] = None
    updated_state["awaiting_confirmation"] = False

    return updated_state


def get_missing_fields(state):
    """
    Identify the information still required for product discovery.
    """
    missing_fields = []

    if not state["category"]:
        missing_fields.append("category")

    if state["budget"] is None:
        missing_fields.append("budget")

    return missing_fields


def reset_state(state):
    """
    Reset the conversation when the user starts a new search.
    """
    return create_initial_state()
