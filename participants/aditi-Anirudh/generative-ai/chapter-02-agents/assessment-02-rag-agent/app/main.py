
from contextlib import ExitStack, asynccontextmanager
from pathlib import Path
import logging
import uuid
from uuid import uuid4
from contextlib import asynccontextmanager
from rag.services.conversation_service import append_message

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Response,
    Cookie,
    UploadFile,
    File,
    Request,
    BackgroundTasks,
)
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from langchain_core.messages import HumanMessage

from rag.graph.checkpointer import create_checkpointer
from rag.graph.workflow import build_rag_graph

from rag.services.conversation_service import (
    create_conversation_file,
    read_conversation,
    delete_conversation_file,
)

from app.repositories import (
    init_db,
    create_user,
    get_user_by_email,
    delete_session,
    create_document,
    get_user_documents,
    get_document_by_id,
    delete_document,
    create_conversation,
    get_user_conversations,
    get_conversation_by_id,
    delete_conversation,
)

from app.schemas import (
    RegisterRequest,
    LoginRequest,
    AuthResponse,
    SessionResponse,
    ProfileResponse,
    LogoutResponse,
    UploadResponse,
    DocumentListResponse,
    DeleteDocumentResponse,
)

from app.auth import (
    get_db,
    hash_password,
    verify_password,
    create_user_session,
    get_current_user,
    hash_session_token,
)

from app.config import settings
from app.tasks import process_document_ingestion


logger = logging.getLogger(__name__)


# =========================================================
# REQUEST SCHEMAS
# =========================================================

class ChatRequest(BaseModel):
    conversation_id: str = Field(
        min_length=1,
        max_length=100,
    )

    query: str = Field(
        min_length=1,
        max_length=10000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
    )


# =========================================================
# APPLICATION LIFESPAN
# =========================================================


# =========================================================
# APPLICATION LIFESPAN
# =========================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()

    async with create_checkpointer() as checkpointer:

        await checkpointer.setup()

        rag_graph = build_rag_graph(
            checkpointer=checkpointer
        )

        app.state.rag_graph = rag_graph

        logger.info(
            "RAG graph initialised with AsyncSqliteSaver."
        )

        yield

    logger.info("RAG application shutdown completed.")


app = FastAPI(lifespan=lifespan)


# =========================================================
# CONFIGURATION
# =========================================================

UPLOAD_DIR = Path("data/uploads")

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".docx",
    ".md",
}

MAX_FILE_SIZE = 20 * 1024 * 1024


# =========================================================
# CENTRAL USER CONTEXT
# =========================================================

def get_request_user(
    request: Request,
    current_user=Depends(get_current_user),
):
    user_context = {
        "user_id": str(current_user.id),
        "username": current_user.username,
        "email": current_user.email,
    }

    request.state.user = user_context
    request.state.user_id = user_context["user_id"]
    request.state.username = user_context["username"]
    request.state.email = user_context["email"]

    return current_user


# =========================================================
# COOKIE HELPER
# =========================================================

def set_session_cookie(
    response: Response,
    token: str,
):
    response.set_cookie(
        key="session_id",
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=settings.SESSION_EXPIRE_HOURS * 3600,
        path="/",
    )


# =========================================================
# REGISTRATION
# =========================================================

@app.post(
    "/register",
    status_code=201,
    response_model=AuthResponse,
)
def register(
    request: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    existing_user = get_user_by_email(
        db,
        request.email,
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    hashed_password = hash_password(
        request.password,
    )

    try:
        user = create_user(
            db=db,
            username=request.username,
            email=request.email,
            password_hash=hashed_password,
        )

        token = create_user_session(
            db,
            user,
        )

        set_session_cookie(
            response,
            token,
        )

        return AuthResponse(
            message="Registration successful",
            authenticated=True,
            user={
                "id": str(user.id),
                "username": user.username,
                "email": user.email,
            },
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email or username already registered",
        )


# =========================================================
# LOGIN
# =========================================================

@app.post(
    "/login",
    response_model=AuthResponse,
)
def login(
    request: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    user = get_user_by_email(
        db,
        request.email,
    )

    if not user or not verify_password(
        request.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    token = create_user_session(
        db,
        user,
    )

    set_session_cookie(
        response,
        token,
    )

    return AuthResponse(
        message="Login successful",
        authenticated=True,
        user={
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
        },
    )


# =========================================================
# CURRENT SESSION
# =========================================================

@app.get(
    "/session",
    response_model=SessionResponse,
)
def session_status(
    request: Request,
    current_user=Depends(get_request_user),
):
    return SessionResponse(
        authenticated=True,
        user=request.state.user,
    )


# =========================================================
# CURRENT USER PROFILE
# =========================================================

@app.get(
    "/me",
    response_model=ProfileResponse,
)
def get_profile(
    request: Request,
    current_user=Depends(get_request_user),
):
    return ProfileResponse(
        user_id=request.state.user_id,
        username=request.state.username,
        email=request.state.email,
    )


# =========================================================
# LOGOUT
# =========================================================

@app.post(
    "/logout",
    response_model=LogoutResponse,
)
def logout(
    response: Response,
    current_user=Depends(get_request_user),
    session_id: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if session_id:
        delete_session(
            db,
            hash_session_token(session_id),
        )

    response.delete_cookie(
        key="session_id",
        path="/",
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
    )

    return LogoutResponse(
        authenticated=False,
        message="Logout successful",
    )


# =========================================================
# DOCUMENT UPLOAD
# =========================================================

@app.post(
    "/upload",
    response_model=UploadResponse,
    status_code=202,
)
async def upload_document(
    background_tasks: BackgroundTasks,
    request: Request,
    file: UploadFile = File(...),
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()

    if (
        not original_name
        or extension not in ALLOWED_EXTENSIONS
    ):
        raise HTTPException(
            status_code=400,
            detail="Unsupported document format",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        await file.close()

        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 20 MB",
        )

    user_id = str(current_user.id)

    user_directory = UPLOAD_DIR / user_id
    user_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    stored_filename = f"{uuid.uuid4()}{extension}"
    file_path = user_directory / stored_filename

    try:
        file_path.write_bytes(content)

        document = create_document(
            db=db,
            user_id=user_id,
            filename=original_name,
            document_path=file_path.as_posix(),
            file_type=extension.lstrip("."),
            file_size=len(content),
        )

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        logger.exception("Document upload failed")

        raise HTTPException(
            status_code=500,
            detail="Document upload failed",
        )

    finally:
        await file.close()

    background_tasks.add_task(
        process_document_ingestion,
        str(document.id),
        user_id,
    )

    return UploadResponse(
        message="Document uploaded. Ingestion has been queued.",
        user=request.state.user,
        document={
            "id": str(document.id),
            "filename": document.filename,
            "user_id": user_id,
            "chunks_created": None,
            "status": "queued",
        },
        ingestion_status="queued",
    )


# =========================================================
# DOCUMENT INGESTION STATUS
# =========================================================

@app.get("/documents/{document_id}/status")
def get_document_ingestion_status(
    document_id: str,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    document = get_document_by_id(
        db=db,
        document_id=document_id,
        user_id=str(current_user.id),
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return {
        "document_id": document.id,
        "status": document.ingestion_status,
        "stage": document.ingestion_stage,
        "error": document.ingestion_error,
    }


# =========================================================
# LIST USER DOCUMENTS
# =========================================================

@app.get(
    "/documents",
    response_model=DocumentListResponse,
)
def list_documents(
    request: Request,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    user_id = request.state.user_id

    documents = get_user_documents(
        db=db,
        user_id=user_id,
    )

    return DocumentListResponse(
        user=request.state.user,
        documents=[
            {
                "id": str(doc.id),
                "filename": doc.filename,
                "file_type": doc.file_type,
                "file_size": doc.file_size,
                "created_at": doc.created_at,
                "ingestion_status": doc.ingestion_status,
                "ingestion_error": doc.ingestion_error,
                "ingestion_stage": doc.ingestion_stage,
            }
            for doc in documents
        ],
    )


# =========================================================
# DELETE DOCUMENT
# =========================================================

@app.delete(
    "/documents/{document_id}",
    response_model=DeleteDocumentResponse,
)
def remove_document(
    document_id: str,
    request: Request,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    user_id = request.state.user_id

    document = get_document_by_id(
        db,
        document_id,
        user_id,
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    file_path = Path(document.document_path)

    try:
        delete_document(
            db,
            document_id,
            user_id,
        )

        if file_path.exists():
            file_path.unlink()

        return DeleteDocumentResponse(
            message="Document deleted successfully",
            user=request.state.user,
            document_id=document_id,
        )

    except Exception:
        db.rollback()

        logger.exception(
            "Could not delete document %s",
            document_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to delete document",
        )


# =========================================================
# CHAT
# =========================================================

@app.post("/chat")
async def chat(
    chat_request: ChatRequest,
    request: Request,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    user_id = request.state.user_id

    # Verify conversation ownership.
    conversation = get_conversation_by_id(
        db=db,
        conversation_id=chat_request.conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    # Conversation JSON file.
    conversation_file = conversation.file_path

    # LangGraph thread configuration.
    thread_id = f"{user_id}:{chat_request.conversation_id}"

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    graph = request.app.state.rag_graph

    try:
        # 1. Save user message.
        append_message(
            file_path=conversation_file,
            role="user",
            content=chat_request.query,
        )

        # 2. Execute RAG graph.
        result = await graph.ainvoke(
            {
                "user_id": str(user_id),
                "conversation_id": chat_request.conversation_id,
                "query": chat_request.query,
                "top_k": chat_request.top_k,
                "messages": [
                    HumanMessage(
                        content=chat_request.query
                    )
                ],
                "retrieved_chunks": [],
                "context": "",
                "sources": [],
                "answer": "",
                "evaluation": {},
            },
            config=config,
        )

        answer = result["answer"]
        sources = result.get("sources", [])
        evaluation = result.get("evaluation", {})

        # 3. Save assistant response with metadata.
        append_message(
            file_path=conversation_file,
            role="assistant",
            content=answer,
            sources=sources,
            evaluation=evaluation,
        )

        # 4. Set title only for the first question.
        if conversation.title == "New conversation":

            title = " ".join(
                chat_request.query.split()
            )

            if len(title) > 60:
                title = title[:57].rstrip() + "..."

            conversation.title = title

            db.commit()
            db.refresh(conversation)

        # 5. Return response to frontend.
        return {
            "status": "success",
            "conversation_id": chat_request.conversation_id,
            "title": conversation.title,
            "answer": answer,
            "sources": sources,
            "evaluation": evaluation,
        }

    except Exception as error:

        db.rollback()

        logger.exception(
            "Chat processing failed for user %s",
            user_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to process chat message.",
        ) from error
    # =========================================================
# CREATE CONVERSATION
# =========================================================

@app.post("/conversations")
def create_new_conversation(
    request: Request,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    user_id = request.state.user_id
    conversation_id = str(uuid4())

    file_path = None

    try:
        file_path = create_conversation_file(
            user_id=user_id,
            conversation_id=conversation_id,
        )

        conversation = create_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
            title="New conversation",
            file_path=file_path,
        )

        return {
            "status": "success",
            "conversation_id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at,
        }

    except Exception as error:
        db.rollback()

        if file_path:
            delete_conversation_file(file_path)

        logger.exception("Conversation creation failed")

        raise HTTPException(
            status_code=500,
            detail="Could not create conversation.",
        ) from error


# =========================================================
# LIST CONVERSATIONS
# =========================================================

@app.get("/conversations")
def list_conversations(
    request: Request,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    user_id = request.state.user_id

    conversations = get_user_conversations(
        db=db,
        user_id=user_id,
    )

    return {
        "conversations": [
            {
                "id": str(conversation.id),
                "title": conversation.title,
                "created_at": conversation.created_at,
                "updated_at": conversation.updated_at,
            }
            for conversation in conversations
        ]
    }


# =========================================================
# RETRIEVE CONVERSATION
# =========================================================

@app.get("/conversations/{conversation_id}")
def retrieve_conversation(
    conversation_id: str,
    request: Request,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    user_id = request.state.user_id

    conversation = get_conversation_by_id(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    try:
        history = read_conversation(
            conversation.file_path
        )

        return {
            "conversation_id": conversation.id,
            "title": conversation.title,
            "messages": history["messages"],
        }

    except (FileNotFoundError, ValueError):
        logger.exception(
            "Conversation history unavailable: %s",
            conversation_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Conversation history could not be loaded.",
        )


# =========================================================
# DELETE CONVERSATION
# =========================================================

@app.delete("/conversations/{conversation_id}")
def remove_conversation(
    conversation_id: str,
    request: Request,
    current_user=Depends(get_request_user),
    db: Session = Depends(get_db),
):
    user_id = request.state.user_id

    conversation = get_conversation_by_id(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    file_path = conversation.file_path

    try:
        deleted = delete_conversation(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
        )

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

        delete_conversation_file(file_path)

        return {
            "status": "success",
            "message": "Conversation deleted.",
            "conversation_id": conversation_id,
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()

        logger.exception(
            "Conversation deletion failed: %s",
            conversation_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Could not delete conversation.",
        ) from error
