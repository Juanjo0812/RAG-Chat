import logging
from pathlib import Path
from uuid import uuid4

from app.core.config import Settings
from app.models.schemas import DocumentSummary, IngestionJobResponse, StoredChunk
from app.rag.chunking import chunk_sections
from app.rag.parsers import extract_sections
from app.services.embedding import EmbeddingService
from app.services.repository import JsonRepository, utcnow
from app.services.storage import LocalFileStorage


logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(
        self,
        *,
        repository: JsonRepository,
        storage: LocalFileStorage,
        embedding_service: EmbeddingService,
        settings: Settings,
    ) -> None:
        self.repository = repository
        self.storage = storage
        self.embedding_service = embedding_service
        self.settings = settings

    def create_job(self, file_ids: list[str]) -> IngestionJobResponse:
        return self.repository.create_ingestion_job(file_ids)

    def get_job(self, job_id: str) -> IngestionJobResponse | None:
        return self.repository.get_ingestion_job(job_id)

    def process_job(self, job_id: str) -> None:
        job = self.repository.get_ingestion_job(job_id)
        if not job:
            return
        job.status = "processing"
        self.repository.update_ingestion_job(job)
        total_chunks = 0
        errors: list[str] = []

        for document in self.repository.get_documents(job.file_ids):
            try:
                updated_document, chunk_count = self._process_document(document)
                total_chunks += chunk_count
                self.repository.update_document(updated_document)
            except Exception as exc:  # pragma: no cover - integration path
                document.status = "failed"
                document.updated_at = utcnow()
                document.last_error = str(exc)
                self.repository.update_document(document)
                errors.append(f"{document.file_name}: {exc}")

        job.chunks_created = total_chunks
        job.errors = errors
        job.status = "failed" if errors and total_chunks == 0 else "completed"
        job.completed_at = utcnow()
        self.repository.update_ingestion_job(job)

    def _process_document(self, document: DocumentSummary) -> tuple[DocumentSummary, int]:
        document.status = "processing"
        document.updated_at = utcnow()
        document.last_error = None
        self.repository.update_document(document)

        sections = extract_sections(Path(document.storage_path))
        for section in sections:
            logger.info(
                "ingestion_section document=%s page=%s extractor=%s low_quality=%s",
                document.id,
                section.get("page"),
                section.get("extractor"),
                section.get("low_quality_text"),
            )
        chunks_payload = chunk_sections(
            sections,
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap,
        )
        logger.info(
            "chunk_metadata document=%s chunks=%s",
            document.id,
            [
                {
                    "page": item.get("page"),
                    "prompt_id": item.get("prompt_id"),
                    "prompt_title": item.get("prompt_title"),
                    "section_type": item.get("section_type"),
                    "extractor": item.get("extractor"),
                }
                for item in chunks_payload[:10]
            ],
        )
        embeddings = self.embedding_service.embed_texts([item["text"] for item in chunks_payload])
        now = utcnow()
        stored_chunks = [
            StoredChunk(
                id=str(uuid4()),
                document_id=document.id,
                file_name=document.file_name,
                page=item.get("page"),
                text=item["text"],
                snippet=item["snippet"],
                prompt_id=item.get("prompt_id"),
                prompt_title=item.get("prompt_title"),
                section_type=item.get("section_type"),
                extractor=item.get("extractor"),
                low_quality_text=bool(item.get("low_quality_text", False)),
                embedding=embeddings[index] if index < len(embeddings) else None,
                created_at=now,
            )
            for index, item in enumerate(chunks_payload)
        ]
        self.repository.replace_chunks(document.id, stored_chunks)
        document.status = "ready"
        document.chunk_count = len(stored_chunks)
        document.updated_at = utcnow()
        return document, len(stored_chunks)
