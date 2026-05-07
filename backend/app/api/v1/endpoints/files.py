from pathlib import Path

from fastapi import APIRouter, File, UploadFile, status

from app.core.config import get_settings
from app.core.errors import bad_request, payload_too_large
from app.models.schemas import FileUploadResponse
from app.services.dependencies import get_document_service


router = APIRouter()


@router.post("/files", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_files(files: list[UploadFile] = File(...)) -> FileUploadResponse:
    settings = get_settings()
    max_size_bytes = settings.max_upload_size_mb * 1024 * 1024
    allowed_extensions = {ext.lower() for ext in settings.allowed_upload_extensions}

    for upload in files:
        file_size = upload.size
        if file_size is None:
            upload.file.seek(0, 2)
            file_size = upload.file.tell()
            upload.file.seek(0)
        if file_size > max_size_bytes:
            raise payload_too_large(
                f"File exceeds maximum upload size of {settings.max_upload_size_mb} MB."
            )
        ext = Path(upload.filename or "").suffix.lower()
        if ext not in allowed_extensions:
            raise bad_request(
                f"Invalid file type '{ext}'. Allowed types: {', '.join(sorted(allowed_extensions))}"
            )

    service = get_document_service()
    documents = await service.upload_files(files)
    return FileUploadResponse(items=documents)
