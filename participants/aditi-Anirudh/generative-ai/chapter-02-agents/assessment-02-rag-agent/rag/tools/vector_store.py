from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from rag.config import FAISS_DIR
from rag.tools.embeddings import get_embeddings


def get_user_index_path(user_id: str):
    return FAISS_DIR / user_id


def create_or_update_index(
    user_id: str,
    chunks: list,
    document_id: str,
    filename: str = None,
):
    embeddings = get_embeddings()

    documents = [
        Document(
            page_content=chunk["content"],
            metadata={
                **chunk["metadata"],
                "user_id": user_id,
                "document_id": document_id,
                "filename": filename or "Unknown document",
            },
        )
        for chunk in chunks
    ]

    index_path = get_user_index_path(user_id)
    index_path.mkdir(parents=True, exist_ok=True)

    if (index_path / "index.faiss").exists():

        vector_store = FAISS.load_local(
            str(index_path),
            embeddings,
            allow_dangerous_deserialization=True,
        )

        vector_store.add_documents(documents)

    else:

        vector_store = FAISS.from_documents(
            documents,
            embeddings,
        )

    vector_store.save_local(str(index_path))

    return vector_store


def load_user_index(user_id: str):

    index_path = get_user_index_path(user_id)

    if not (index_path / "index.faiss").exists():
        return None

    return FAISS.load_local(
        str(index_path),
        get_embeddings(),
        allow_dangerous_deserialization=True,
    )