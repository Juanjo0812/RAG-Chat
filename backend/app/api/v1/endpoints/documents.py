from fastapi import APIRouter, Query, status

from app.core.errors import not_found
from app.models.schemas import DocumentListResponse
from app.services.dependencies import get_document_service


router = APIRouter()


@router.get("/documents", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> DocumentListResponse:
    service = get_document_service()
    return service.list_documents(page=page, page_size=page_size)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: str) -> None:
    service = get_document_service()
    if not service.delete_document(document_id):
        raise not_found(f"Document {document_id} not found.")
