from fastapi import UploadFile

from app.models.schemas import DocumentListResponse, DocumentSummary
from app.services.repository import JsonRepository
from app.services.storage import LocalFileStorage


class DocumentService:
    def __init__(self, repository: JsonRepository, storage: LocalFileStorage) -> None:
        self.repository = repository
        self.storage = storage

    async def upload_files(self, files: list[UploadFile]) -> list[DocumentSummary]:
        documents: list[DocumentSummary] = []
        for upload in files:
            stored = await self.storage.save_upload(upload)
            documents.append(self.repository.create_document(stored))
        return documents

    def delete_document(self, document_id: str) -> bool:
        if not self.repository.delete_document(document_id):
            return False
        self.repository.delete_chunks_by_document(document_id)
        self.storage.delete_raw_files(document_id)
        return True

    def list_documents(self, *, page: int, page_size: int) -> DocumentListResponse:
        items, total = self.repository.list_documents(page=page, page_size=page_size)
        pages = max(1, (total + page_size - 1) // page_size) if total else 1
        return DocumentListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
