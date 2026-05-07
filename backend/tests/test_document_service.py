import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock

from app.core.config import Settings
from app.models.schemas import DocumentSummary
from app.services.documents import DocumentService
from app.services.repository import JsonRepository
from app.services.storage import LocalFileStorage


class DocumentServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)
        self.settings = Settings(
            data_dir=self.base_path / "data",
            raw_dir=self.base_path / "data" / "raw",
            processed_dir=self.base_path / "data" / "processed",
            repository_file=self.base_path / "data" / "processed" / "repository.json",
        )
        self.repo = JsonRepository(self.settings)
        self.storage = LocalFileStorage(self.settings)
        self.service = DocumentService(self.repo, self.storage)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_delete_document_returns_true_and_cleans_up(self) -> None:
        now = datetime.now(timezone.utc)
        doc = DocumentSummary(
            id="doc-1",
            file_name="test.pdf",
            status="ready",
            chunk_count=2,
            storage_path="/tmp/test.pdf",
            uploaded_at=now,
            updated_at=now,
        )
        self.repo.create_document(doc.model_dump(mode="json"))
        result = self.service.delete_document("doc-1")
        self.assertTrue(result)
        self.assertIsNone(self.repo.get_document("doc-1"))

    def test_delete_document_returns_false_for_missing_document(self) -> None:
        result = self.service.delete_document("nonexistent")
        self.assertFalse(result)

    def test_delete_document_removes_chunks_and_raw_files(self) -> None:
        from app.models.schemas import StoredChunk
        now = datetime.now(timezone.utc)
        doc = DocumentSummary(
            id="doc-1",
            file_name="test.pdf",
            status="ready",
            chunk_count=2,
            storage_path="/tmp/test.pdf",
            uploaded_at=now,
            updated_at=now,
        )
        self.repo.create_document(doc.model_dump(mode="json"))
        chunk1 = StoredChunk(
            id="c1", document_id="doc-1", file_name="test.pdf", text="hello", snippet="hello", created_at=now
        )
        chunk2 = StoredChunk(
            id="c2", document_id="doc-1", file_name="test.pdf", text="world", snippet="world", created_at=now
        )
        self.repo.replace_chunks("doc-1", [chunk1, chunk2])
        doc_dir = self.settings.raw_dir / "doc-1"
        doc_dir.mkdir(parents=True)
        (doc_dir / "source.pdf").write_text("pdf content")

        self.service.delete_document("doc-1")

        self.assertEqual(self.repo.list_chunks(), [])
        self.assertFalse(doc_dir.exists())


if __name__ == "__main__":
    unittest.main()
