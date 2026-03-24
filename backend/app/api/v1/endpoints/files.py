from fastapi import APIRouter, File, UploadFile, status

from app.models.schemas import FileUploadResponse
from app.services.dependencies import get_document_service


router = APIRouter()


@router.post("/files", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_files(files: list[UploadFile] = File(...)) -> FileUploadResponse:
    service = get_document_service()
    documents = await service.upload_files(files)
    return FileUploadResponse(items=documents)
