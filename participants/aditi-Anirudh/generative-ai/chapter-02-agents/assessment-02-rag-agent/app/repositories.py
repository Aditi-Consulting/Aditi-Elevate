
from sqlalchemy import (
    create_engine,
    select,
    delete,
)
from sqlalchemy.orm import (
    sessionmaker,
    Session,
)

from app.models import (
    Base,
    User,
    UserSession,
    Document,
)
from app.config import settings
from datetime import datetime, timezone
from sqlalchemy import select
from app.models import Conversation


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

if not settings.DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is not configured"
    )


connect_args = {}

if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False


engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


# =========================================================
# DATABASE INITIALISATION
# =========================================================

def init_db():
    """
    Create missing database tables.

    Note:
    create_all() does not migrate existing tables.
    Use the migration script for new columns.
    """

    Base.metadata.create_all(
        bind=engine
    )


# =========================================================
# USER OPERATIONS
# =========================================================

def create_user(
    db: Session,
    username: str,
    email: str,
    password_hash: str,
):

    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
    )

    try:

        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    except Exception:

        db.rollback()
        raise


def get_user_by_email(
    db: Session,
    email: str,
):

    statement = select(User).where(
        User.email == email
    )

    return db.scalar(statement)


def get_user_by_id(
    db: Session,
    user_id: str,
):

    statement = select(User).where(
        User.id == user_id
    )

    return db.scalar(statement)


def delete_user(
    db: Session,
    user_id: str,
):

    statement = delete(User).where(
        User.id == user_id
    )

    try:

        result = db.execute(statement)
        db.commit()

        return result.rowcount > 0

    except Exception:

        db.rollback()
        raise


# =========================================================
# SESSION OPERATIONS
# =========================================================

def create_session(
    db: Session,
    user_id: str,
    token_hash: str,
    expires_at,
):

    session = UserSession(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
    )

    try:

        db.add(session)
        db.commit()
        db.refresh(session)

        return session

    except Exception:

        db.rollback()
        raise


def get_session_by_token(
    db: Session,
    token_hash: str,
):

    statement = select(UserSession).where(
        UserSession.token_hash == token_hash
    )

    return db.scalar(statement)


def delete_session(
    db: Session,
    token_hash: str,
):

    statement = delete(UserSession).where(
        UserSession.token_hash == token_hash
    )

    try:

        db.execute(statement)
        db.commit()

    except Exception:

        db.rollback()
        raise


# =========================================================
# DOCUMENT OPERATIONS
# =========================================================

VALID_INGESTION_STATUSES = {
    "not_started",
    "queued",
    "processing",
    "indexed",
    "failed",
}


def create_document(
    db: Session,
    user_id: str,
    filename: str,
    document_path: str,
    file_type: str,
    file_size: int,
):
    """
    Save a new document.

    New documents always start with queued status.
    """

    document = Document(
        user_id=user_id,
        filename=filename,
        document_path=document_path,
        file_type=file_type,
        file_size=file_size,
        ingestion_status="queued",
        ingestion_error=None,
    )

    try:

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    except Exception:

        db.rollback()
        raise


def get_user_documents(
    db: Session,
    user_id: str,
):

    statement = (
        select(Document)
        .where(
            Document.user_id == user_id
        )
        .order_by(
            Document.created_at.desc()
        )
    )

    return db.scalars(statement).all()


def get_document_by_id(
    db: Session,
    document_id: str,
    user_id: str,
):

    statement = select(Document).where(
        Document.id == document_id,
        Document.user_id == user_id,
    )

    return db.scalar(statement)


def delete_document(
    db: Session,
    document_id: str,
    user_id: str,
):

    document = get_document_by_id(
        db=db,
        document_id=document_id,
        user_id=user_id,
    )

    if not document:
        return None

    try:

        db.delete(document)
        db.commit()

        return document

    except Exception:

        db.rollback()
        raise


# =========================================================
# INGESTION STATUS OPERATIONS
# =========================================================

def update_document_ingestion_status(
    db: Session,
    document_id: str,
    user_id: str,
    status: str,
    error: str | None = None,
):
    """
    Update document ingestion status.

    Supported states:
        not_started
        queued
        processing
        indexed
        failed
    """

    if status not in VALID_INGESTION_STATUSES:

        raise ValueError(
            f"Invalid ingestion status: {status}"
        )

    document = get_document_by_id(
        db=db,
        document_id=document_id,
        user_id=user_id,
    )

    if not document:
        return None

    try:

        document.ingestion_status = status
        document.ingestion_error = (
            error[:2000] if error else None
        )

        db.commit()
        db.refresh(document)

        return document

    except Exception:

        db.rollback()
        raise


def get_documents_by_ingestion_status(
    db: Session,
    status: str,
    user_id: str | None = None,
):
    """
    Retrieve documents filtered by ingestion status.

    Useful for monitoring and future worker implementations.
    """

    if status not in VALID_INGESTION_STATUSES:

        raise ValueError(
            f"Invalid ingestion status: {status}"
        )

    statement = select(Document).where(
        Document.ingestion_status == status
    )

    if user_id is not None:

        statement = statement.where(
            Document.user_id == user_id
        )

    statement = statement.order_by(
        Document.created_at.asc()
    )

    return db.scalars(statement).all()

from datetime import datetime, timezone


def create_conversation(
    db,
    conversation_id: str,
    user_id: str,
    title: str,
    file_path: str,
):
    """
    Create a conversation metadata record.
    """

    conversation = Conversation(
        id=conversation_id,
        user_id=user_id,
        title=title,
        file_path=file_path,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_user_conversations(
    db,
    user_id: str,
):
    """
    Return all conversations belonging to a user.
    Most recently updated conversations come first.
    """

    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def get_conversation_by_id(
    db,
    conversation_id: str,
    user_id: str,
):
    """
    Fetch one conversation belonging to the user.
    """

    return (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
        )
        .first()
    )


def update_conversation_title(
    db,
    conversation_id: str,
    user_id: str,
    title: str,
):
    """
    Update the conversation title.
    """

    conversation = get_conversation_by_id(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        return None

    conversation.title = title
    conversation.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(conversation)

    return conversation


def update_conversation_timestamp(
    db,
    conversation_id: str,
    user_id: str,
):
    """
    Update last activity timestamp.
    """

    conversation = get_conversation_by_id(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        return None

    conversation.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(conversation)

    return conversation


def delete_conversation(
    db,
    conversation_id: str,
    user_id: str,
):
    """
    Delete a conversation metadata record.
    """

    conversation = get_conversation_by_id(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        return False

    db.delete(conversation)
    db.commit()

    return True

