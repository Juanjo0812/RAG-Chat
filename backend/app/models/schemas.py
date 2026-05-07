from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ChatHistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class ChatSettings(BaseModel):
    temperature: float = Field(default=0.3, ge=0, le=2)
    max_tokens: int = Field(default=1024, ge=128, le=8192)
    system_prompt: str = Field(
        default="You are a grounded assistant. Only answer from the provided sources and cite them."
    )


class Citation(BaseModel):
    source_number: int
    document_id: str
    chunk_id: str
    file_name: str
    page: int | None = None
    snippet: str
    prompt_id: int | None = None
    prompt_title: str | None = None
    section_type: str | None = None


class RetrievedChunk(BaseModel):
    chunk_id: str
    document_id: str
    file_name: str
    page: int | None = None
    snippet: str
    prompt_id: int | None = None
    prompt_title: str | None = None
    section_type: str | None = None
    lexical_score: float = 0.0
    vector_score: float = 0.0
    rrf_score: float = 0.0
    rerank_score: float = 0.0


class ChatFinalResponse(BaseModel):
    answer: str
    citations: list[Citation]
    support_level: Literal["supported", "partial", "not_supported"]
    retrieval_debug: list[RetrievedChunk] | None = None
    standalone_query: str | None = None


class RetrievalDebugResponse(BaseModel):
    standalone_query: str
    detected_prompt_id: int | None = None
    lexical: list[RetrievedChunk]
    vector: list[RetrievedChunk]
    fused: list[RetrievedChunk]
    reranked: list[RetrievedChunk]
    support_level: Literal["supported", "partial", "not_supported"]


class ChatRequest(BaseModel):
    chat_id: str | None = None
    message: str = Field(min_length=1)
    history: list[ChatHistoryItem] = Field(default_factory=list)
    document_ids: list[str] = Field(default_factory=list)
    model: str | None = None
    settings: ChatSettings = Field(default_factory=ChatSettings)
    include_debug: bool = True


class DocumentSummary(BaseModel):
    id: str
    file_name: str
    content_type: str | None = None
    status: Literal["uploaded", "processing", "ready", "failed"] = "uploaded"
    chunk_count: int = 0
    storage_path: str
    uploaded_at: datetime
    updated_at: datetime
    last_error: str | None = None


class FileUploadResponse(BaseModel):
    items: list[DocumentSummary]


class DocumentListResponse(BaseModel):
    items: list[DocumentSummary]
    total: int
    page: int
    page_size: int
    pages: int


class IngestionCreateRequest(BaseModel):
    file_ids: list[str] = Field(min_length=1)


class IngestionJobResponse(BaseModel):
    id: str
    status: Literal["queued", "processing", "completed", "failed"]
    file_ids: list[str]
    chunks_created: int = 0
    errors: list[str] = Field(default_factory=list)
    started_at: datetime
    completed_at: datetime | None = None


class StoredChunk(BaseModel):
    id: str
    document_id: str
    file_name: str
    page: int | None = None
    text: str
    snippet: str
    prompt_id: int | None = None
    prompt_title: str | None = None
    section_type: str | None = None
    extractor: str | None = None
    low_quality_text: bool = False
    embedding: list[float] | None = None
    created_at: datetime


class StoredChatMessage(BaseModel):
    id: str
    chat_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class ChatSessionSummary(BaseModel):
    id: str
    title: str | None = None
    updated_at: datetime


class ChatListResponse(BaseModel):
    items: list[ChatSessionSummary]
    total: int


class ChatMessageListResponse(BaseModel):
    items: list[StoredChatMessage]
