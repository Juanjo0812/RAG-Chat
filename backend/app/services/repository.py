import json
import threading
from datetime import datetime, timezone
from uuid import uuid4

from app.core.config import Settings
from app.models.schemas import DocumentSummary, IngestionJobResponse, StoredChatMessage, StoredChunk


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class JsonRepository:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.path = settings.repository_file
        self.lock = threading.RLock()
        if not self.path.exists():
            self._save(
                {
                    "documents": {},
                    "chunks": {},
                    "ingestions": {},
                    "chat_sessions": {},
                    "chat_messages": {},
                }
            )

    def _load(self) -> dict:
        with self.path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _save(self, payload: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=True)

    def create_document(self, payload: dict) -> DocumentSummary:
        document = DocumentSummary(
            id=payload["id"],
            file_name=payload["file_name"],
            content_type=payload.get("content_type"),
            status="uploaded",
            chunk_count=0,
            storage_path=payload["storage_path"],
            uploaded_at=payload["uploaded_at"],
            updated_at=payload["updated_at"],
            last_error=None,
        )
        with self.lock:
            state = self._load()
            state["documents"][document.id] = document.model_dump(mode="json")
            self._save(state)
        return document

    def list_documents(self, *, page: int, page_size: int) -> tuple[list[DocumentSummary], int]:
        with self.lock:
            state = self._load()
            documents = [DocumentSummary.model_validate(item) for item in state["documents"].values()]
        documents.sort(key=lambda item: item.uploaded_at, reverse=True)
        total = len(documents)
        start = (page - 1) * page_size
        end = start + page_size
        return documents[start:end], total

    def get_document(self, document_id: str) -> DocumentSummary | None:
        with self.lock:
            state = self._load()
            payload = state["documents"].get(document_id)
        return DocumentSummary.model_validate(payload) if payload else None

    def get_documents(self, document_ids: list[str]) -> list[DocumentSummary]:
        return [doc for doc in (self.get_document(document_id) for document_id in document_ids) if doc]

    def update_document(self, document: DocumentSummary) -> DocumentSummary:
        with self.lock:
            state = self._load()
            state["documents"][document.id] = document.model_dump(mode="json")
            self._save(state)
        return document

    def create_ingestion_job(self, file_ids: list[str]) -> IngestionJobResponse:
        job = IngestionJobResponse(
            id=str(uuid4()),
            status="queued",
            file_ids=file_ids,
            chunks_created=0,
            errors=[],
            started_at=utcnow(),
            completed_at=None,
        )
        with self.lock:
            state = self._load()
            state["ingestions"][job.id] = job.model_dump(mode="json")
            self._save(state)
        return job

    def get_ingestion_job(self, job_id: str) -> IngestionJobResponse | None:
        with self.lock:
            state = self._load()
            payload = state["ingestions"].get(job_id)
        return IngestionJobResponse.model_validate(payload) if payload else None

    def update_ingestion_job(self, job: IngestionJobResponse) -> IngestionJobResponse:
        with self.lock:
            state = self._load()
            state["ingestions"][job.id] = job.model_dump(mode="json")
            self._save(state)
        return job

    def replace_chunks(self, document_id: str, chunks: list[StoredChunk]) -> None:
        with self.lock:
            state = self._load()
            for chunk_id, payload in list(state["chunks"].items()):
                if payload["document_id"] == document_id:
                    del state["chunks"][chunk_id]
            for chunk in chunks:
                state["chunks"][chunk.id] = chunk.model_dump(mode="json")
            self._save(state)

    def list_chunks(self, document_ids: list[str] | None = None) -> list[StoredChunk]:
        with self.lock:
            state = self._load()
            chunks = [StoredChunk.model_validate(item) for item in state["chunks"].values()]
        if document_ids:
            allowed = set(document_ids)
            chunks = [chunk for chunk in chunks if chunk.document_id in allowed]
        return chunks

    def save_chat_message(self, chat_id: str, role: str, content: str) -> StoredChatMessage:
        message = StoredChatMessage(
            id=str(uuid4()),
            chat_id=chat_id,
            role=role,
            content=content,
            created_at=utcnow(),
        )
        with self.lock:
            state = self._load()
            session = state["chat_sessions"].setdefault(chat_id, {"id": chat_id, "updated_at": message.created_at.isoformat()})
            session["updated_at"] = message.created_at.isoformat()
            state["chat_messages"][message.id] = message.model_dump(mode="json")
            self._save(state)
        return message
