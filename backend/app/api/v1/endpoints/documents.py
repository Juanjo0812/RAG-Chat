from fastapi import APIRouter, Query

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
