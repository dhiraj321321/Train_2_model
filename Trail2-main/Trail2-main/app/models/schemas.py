from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional
from datetime import datetime


# =========================
# 🔐 AUTH SCHEMAS
# =========================

class UserRegister(BaseModel):
    full_name: str
    email: EmailStr
    password: str = Field(..., max_length=512)  # Allow longer passwords, will truncate at hashing
    department: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., max_length=512)


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: Optional[str] = "employee"
    department: Optional[str] = None
    is_active: Optional[bool] = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# =========================
# 🤖 RAG SCHEMAS
# =========================

class QueryRequest(BaseModel):
    question: str
    top_k: int = 4


class SourceDoc(BaseModel):
    filename: str
    page: Optional[int] = None
    excerpt: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceDoc]
    is_fallback: bool
    contact_email: str
    question: str


class IngestResponse(BaseModel):
    message: str
    filename: str
    chunks_created: int