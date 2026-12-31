from pathlib import Path

from rag.tools.document_loader import load_document
from rag.tools.chunking import chunk_documents
from rag.tools.vector_store import create_or_update_index


def ingest_document(
    user_id: str,
    document_id: str,
    document_path: str,
    progress_callback=None,
    filename: str | None = None,
):
    """
    Ingest a document into the user's FAISS index.

    1. Extract document text.
    2. Split extracted text into chunks.
    3. Generate embeddings.
    4. Store chunks and citation metadata in FAISS.
    """

    # Extract the original filename
    filename = filename or Path(document_path).name

    # Stage 1: Extract document text
    pages = load_document(document_path)

    if not pages:
        raise ValueError(
            "No extractable text found in document"
        )

    # Stage 2: Chunk the extracted text
    if progress_callback:
        progress_callback("chunking")

    chunks = chunk_documents(pages)

    if not chunks:
        raise ValueError(
            "No extractable text found in document"
        )

    # Stage 3: Generate embeddings and update FAISS
    if progress_callback:
        progress_callback("embedding_and_indexing")

    create_or_update_index(
        user_id=user_id,
        chunks=chunks,
        document_id=document_id,
        filename=filename,
    )

    return {
        "document_id": document_id,
        "user_id": user_id,
        "filename": filename,
        "pages": len(pages),
        "chunks": len(chunks),
        "status": "indexed",
    }