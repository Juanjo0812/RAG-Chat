import shutil
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import Settings


class LocalFileStorage:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def delete_raw_files(self, document_id: str) -> None:
        target_dir = self.settings.raw_dir / document_id
        if target_dir.exists():
            shutil.rmtree(target_dir)

    async def save_upload(self, upload: UploadFile) -> dict:
        document_id = str(uuid4())
        suffix = Path(upload.filename or "").suffix.lower()
        target_dir = self.settings.raw_dir / document_id
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / f"source{suffix}"

        with target_path.open("wb") as handle:
            shutil.copyfileobj(upload.file, handle)

        stat = target_path.stat()
        timestamp = datetime.now(timezone.utc)
        return {
            "id": document_id,
            "file_name": upload.filename or target_path.name,
            "content_type": upload.content_type,
            "storage_path": str(target_path),
            "size": stat.st_size,
            "uploaded_at": timestamp,
            "updated_at": timestamp,
        }
