
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


# =========================================================
# AUTHENTICATION REQUEST SCHEMAS
# =========================================================

class RegisterRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=100,
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )


class LoginRequest(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )


# =========================================================
# USER RESPONSE SCHEMAS
# =========================================================

class UserResponse(BaseModel):
    id: str
    username: str
    email: EmailStr


class SessionUserResponse(BaseModel):
    user_id: str
    username: str
    email: EmailStr


# =========================================================
# AUTHENTICATION RESPONSE SCHEMAS
# =========================================================

class AuthResponse(BaseModel):
    message: str
    authenticated: bool
    user: UserResponse


class SessionResponse(BaseModel):
    authenticated: bool
    user: SessionUserResponse


class ProfileResponse(BaseModel):
    user_id: str
    username: str
    email: EmailStr


class LogoutResponse(BaseModel):
    authenticated: bool
    message: str


# =========================================================
# DOCUMENT RESPONSE SCHEMAS
# =========================================================

class UploadedDocumentResponse(BaseModel):
    id: str
    filename: str
    user_id: str
    chunks_created: int | None = None
    status: str


class UploadResponse(BaseModel):
    message: str
    user: SessionUserResponse
    document_id: str | None = None
    document: UploadedDocumentResponse | None = None
    ingestion_status: str | None = None
class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=10000)
    conversation_id: str | None = None


class DocumentResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size: int
    created_at: datetime
    ingestion_stage: str | None = None

    ingestion_status: str
    ingestion_error: str | None = None


class DocumentListResponse(BaseModel):
    user: SessionUserResponse
    documents: list[DocumentResponse]


class DeleteDocumentResponse(BaseModel):
    message: str
    user: SessionUserResponse
    document_id: str
