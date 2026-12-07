
from functools import lru_cache

import numpy as np


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def load_embedding_model():
    """Load the model once and reuse it."""

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def create_product_text(product):
    """Combine product information into searchable text."""

    specifications = product.get("specifications", {})

    return (
        f"{product.get('name', '')}. "
        f"Category: {product.get('category', '')}. "
        f"Brand: {product.get('brand', '')}. "
        f"{product.get('description', '')}. "
        f"Specifications: {specifications}"
    )


def rank_products(query, products, top_k=5):
    """
    Rank already-filtered products by semantic similarity.

    Returns copies of products with a similarity_score.
    """

    if not query or not query.strip() or not products:
        return []

    model = load_embedding_model()

    product_texts = [
        create_product_text(product)
        for product in products
    ]

    # Generate normalized embeddings.
    embeddings = model.encode(
        [query] + product_texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = embeddings[0]
    product_embeddings = embeddings[1:]

    # Dot product of normalized vectors = cosine similarity.
    scores = np.dot(product_embeddings, query_embedding)

    ranked_products = []

    for product, score in zip(products, scores):
        result = product.copy()
        result["similarity_score"] = float(score)
        ranked_products.append(result)

    ranked_products.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return ranked_products[:top_k]
