from rag.config import TOP_K
from rag.tools.retrieval import retrieve_documents


def retrieve_context(
    user_id: str,
    query: str,
    top_k: int = TOP_K,
):
    """
    Retrieval stage of the RAG pipeline.

    1. Retrieve relevant chunks.
    2. Prepare numbered context references.
    3. Collect citation metadata.
    """

    retrieved_chunks = retrieve_documents(
        user_id=user_id,
        query=query,
        top_k=top_k,
    )

    if not retrieved_chunks:
        return {
            "query": query,
            "chunks": [],
            "context": "",
            "sources": [],
        }

    context_parts = []
    sources = []

    for index, chunk in enumerate(
        retrieved_chunks,
        start=1,
    ):

        metadata = chunk.get("metadata", {})

        filename = metadata.get(
            "filename",
            "Unknown document",
        )

        page = metadata.get("page")
        document_id = metadata.get("document_id")
        chunk_index = metadata.get("chunk_index")

        # Build the source reference for the LLM.
        source_reference = f"[{index}]"

        source_description = (
            f"{source_reference} "
            f"Document: {filename}"
        )

        if page is not None:
            source_description += f", Page: {page}"

        context_parts.append(
            f"{source_description}\n"
            f"Content:\n{chunk['content']}"
        )

        # Preserve citation metadata for the frontend.
        sources.append({
            "source": index,
            "document_id": document_id,
            "filename": filename,
            "page": page,
            "chunk_index": chunk_index,
            "distance": chunk.get("distance"),
            "content": chunk["content"],
        })

    context = "\n\n".join(context_parts)

    return {
        "query": query,
        "chunks": retrieved_chunks,
        "context": context,
        "sources": sources,
    }