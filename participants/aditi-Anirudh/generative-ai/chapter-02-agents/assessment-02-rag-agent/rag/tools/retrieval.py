
from rag.config import TOP_K, MAX_DISTANCE
from rag.tools.vector_store import load_user_index


def retrieve_documents(
    user_id: str,
    query: str,
    top_k: int = TOP_K,
):
    """
    Retrieve relevant document chunks from
    the authenticated user's FAISS index.
    """

    if not user_id:
        raise ValueError("user_id is required")

    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    vector_store = load_user_index(user_id)

    if vector_store is None:
        return []

    results = vector_store.similarity_search_with_score(
        query.strip(),
        k=top_k,
    )

    retrieved_chunks = []

    for document, score in results:

        # Defence in depth: verify ownership.
        if document.metadata.get("user_id") != user_id:
            continue

        if score > MAX_DISTANCE:
            continue

        retrieved_chunks.append({
            "content": document.page_content,
            "metadata": document.metadata,
            "distance": float(score),
        })

    return retrieved_chunks
