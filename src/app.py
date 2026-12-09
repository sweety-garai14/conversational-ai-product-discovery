import sys
from pathlib import Path

import streamlit as st

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.assistant import process_message
from src.conversation import create_initial_state
from src.shortlist import get_shortlist


# Page configuration
st.set_page_config(
    page_title="Product Discovery Assistant",
    page_icon="🛍️",
    layout="wide"
)

st.title("🛍️ Product Discovery Assistant")
st.caption(
    "Describe what you need, share your budget, "
    "and discover matching products."
)


# Initialize conversation state
if "conversation_state" not in st.session_state:
    st.session_state.conversation_state = create_initial_state()

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
with st.sidebar:
    st.header("Conversation")
    st.write("Your requirements are remembered during this session.")

    if st.button("Start a new conversation"):
        st.session_state.conversation_state = create_initial_state()
        st.session_state.messages = []
        st.rerun()

        st.divider()
    st.subheader("❤️ Your Shortlist")

    saved_products = get_shortlist()

    if saved_products:
        for product in saved_products:
            st.write(f"**{product['name']}**")
            st.write(f"Price: ₹{product['price']}")
            st.caption(f"Product ID: {product['product_id']}")
    else:
        st.info("Your shortlist is empty.")


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Display products associated with this message
        if message.get("products"):
            for product in message["products"]:
                with st.container(border=True):
                    st.subheader(product["name"])

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write(f"**Price:** ₹{product['price']}")

                    with col2:
                        score = product.get("similarity_score")
                        if score is not None:
                            st.write(
                                f"**Similarity:** {score:.3f}"
                            )

                    st.write(product.get("description", ""))

                    with st.expander("View specifications"):
                        st.json(product.get("specifications", {}))


# Chat input
user_input = st.chat_input(
    "What product are you looking for?"
)


if user_input:

    # Display and store user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Process the message
    with st.spinner("Finding products for you..."):
        try:
            result = process_message(
                user_input,
                st.session_state.conversation_state
            )

            st.session_state.conversation_state = result["state"]

            # Store assistant response and products
            st.session_state.messages.append({
                "role": "assistant",
                "content": result["response"],
                "products": result["products"]
            })

        except Exception as error:
            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    "Sorry, something went wrong while processing "
                    "your request. Please try again. "
                    f"Error: {error}"
                )
            })

    st.rerun()
