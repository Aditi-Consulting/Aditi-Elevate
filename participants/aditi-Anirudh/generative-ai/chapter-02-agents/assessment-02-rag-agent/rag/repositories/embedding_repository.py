
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.models import EmbeddingRecord


def create_embedding_records(
    db: Session,
    user_id: str,
    embedding_data: list
):

    records = []

    for item in embedding_data:

        record = EmbeddingRecord(
            embedding_id=item["embedding_id"],
            chunk_id=item["chunk_id"],
            user_id=user_id,
            model_name=item["model_name"],
            vector_dimension=item["vector_dimension"]
        )

        records.append(record)

    db.add_all(records)
    db.flush()

    return records


def get_embedding_by_id(
    db: Session,
    embedding_id: str,
    user_id: str
):

    statement = select(EmbeddingRecord).where(
        EmbeddingRecord.embedding_id == embedding_id,
        EmbeddingRecord.user_id == user_id
    )

    return db.scalar(statement)


def get_embeddings_by_chunk(
    db: Session,
    chunk_id: str,
    user_id: str
):

    statement = select(EmbeddingRecord).where(
        EmbeddingRecord.chunk_id == chunk_id,
        EmbeddingRecord.user_id == user_id
    )

    return db.scalars(statement).all()


def get_document_embedding_records(
    db: Session,
    chunk_ids: list[str],
    user_id: str
):

    if not chunk_ids:
        return []

    statement = select(EmbeddingRecord).where(
        EmbeddingRecord.chunk_id.in_(chunk_ids),
        EmbeddingRecord.user_id == user_id
    )

    return db.scalars(statement).all()


def delete_chunk_embeddings(
    db: Session,
    chunk_ids: list[str],
    user_id: str
):

    if not chunk_ids:
        return 0

    statement = delete(EmbeddingRecord).where(
        EmbeddingRecord.chunk_id.in_(chunk_ids),
        EmbeddingRecord.user_id == user_id
    )

    result = db.execute(statement)

    return result.rowcount
