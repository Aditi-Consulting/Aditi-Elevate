
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.models import Chunk


def create_chunks(
    db: Session,
    user_id: str,
    document_id: str,
    chunks: list
):

    records = []

    for chunk in chunks:

        record = Chunk(
            user_id=user_id,
            document_id=document_id,
            chunk_index=chunk["chunk_index"],
            original_text=chunk["original_text"],
            cleaned_text=chunk["cleaned_text"],
            lemmatized_text=chunk["lemmatized_text"],
            keywords=chunk["keywords"],
            page_number=chunk["page_number"]
        )

        records.append(record)

    db.add_all(records)
    db.flush()

    return records


def get_chunk(
    db: Session,
    chunk_id: str,
    user_id: str
):

    statement = select(Chunk).where(
        Chunk.chunk_id == chunk_id,
        Chunk.user_id == user_id
    )

    return db.scalar(statement)


def get_document_chunks(
    db: Session,
    document_id: str,
    user_id: str
):

    statement = (
        select(Chunk)
        .where(
            Chunk.document_id == document_id,
            Chunk.user_id == user_id
        )
        .order_by(Chunk.chunk_index)
    )

    return db.scalars(statement).all()


def search_chunks_by_keywords(
    db: Session,
    user_id: str,
    keywords: list[str],
    limit: int = 20
):

    statement = select(Chunk).where(
        Chunk.user_id == user_id
    )

    chunks = db.scalars(statement).all()

    # Initial lexical matching.
    # We'll improve this using SQLite FTS5 later.
    matched = []

    search_terms = {
        keyword.casefold()
        for keyword in keywords
    }

    for chunk in chunks:

        stored_keywords = {
            keyword.casefold()
            for keyword in chunk.keywords
        }

        matched_keywords = stored_keywords.intersection(
            search_terms
        )

        if matched_keywords:

            matched.append({
                "chunk": chunk,
                "matched_keywords": list(matched_keywords),
                "match_count": len(matched_keywords)
            })

    matched.sort(
        key=lambda item: item["match_count"],
        reverse=True
    )

    return matched[:limit]


def delete_document_chunks(
    db: Session,
    document_id: str,
    user_id: str
):

    statement = delete(Chunk).where(
        Chunk.document_id == document_id,
        Chunk.user_id == user_id
    )

    result = db.execute(statement)

    return result.rowcount
