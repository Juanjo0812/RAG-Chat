import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app
from app.models.schemas import DocumentSummary
from app.services.chat import ChatService
from app.services.documents import DocumentService
from app.services.repository import JsonRepository
from app.services.storage import LocalFileStorage


class DocumentEndpointTests(unittest.TestCase):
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
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_delete_document_returns_204_for_existing(self) -> None:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        doc = DocumentSummary(
            id="doc-1",
            file_name="test.pdf",
            status="ready",
            chunk_count=0,
            storage_path="/tmp/test.pdf",
            uploaded_at=now,
            updated_at=now,
        )
        self.repo.create_document(doc.model_dump(mode="json"))
        with patch("app.api.v1.endpoints.documents.get_document_service", return_value=self.service):
            response = self.client.delete("/api/v1/documents/doc-1")
        self.assertEqual(response.status_code, 204)
        self.assertIsNone(self.repo.get_document("doc-1"))

    def test_delete_document_returns_404_for_missing(self) -> None:
        with patch("app.api.v1.endpoints.documents.get_document_service", return_value=self.service):
            response = self.client.delete("/api/v1/documents/nonexistent")
        self.assertEqual(response.status_code, 404)

    def test_delete_document_removes_chunks_and_raw_files(self) -> None:
        from datetime import datetime, timezone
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

        with patch("app.api.v1.endpoints.documents.get_document_service", return_value=self.service):
            response = self.client.delete("/api/v1/documents/doc-1")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.repo.list_chunks(), [])
        self.assertFalse(doc_dir.exists())


class ChatEndpointTests(unittest.TestCase):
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
        self.chat_service = ChatService(
            repository=self.repo,
            embedding_service=MagicMock(),
            rerank_service=MagicMock(),
            llm_service=MagicMock(),
            settings=self.settings,
        )
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_list_chats_returns_chats(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "hello")
        self.repo.save_chat_message("chat-2", "user", "world")
        with patch("app.api.v1.endpoints.chat.get_chat_service", return_value=self.chat_service):
            response = self.client.get("/api/v1/chats")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["total"], 2)
        self.assertEqual(len(payload["items"]), 2)

    def test_get_chat_messages_returns_messages(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "first")
        self.repo.save_chat_message("chat-1", "assistant", "second")
        with patch("app.api.v1.endpoints.chat.get_chat_service", return_value=self.chat_service):
            response = self.client.get("/api/v1/chats/chat-1/messages")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["items"]), 2)
        self.assertEqual(payload["items"][0]["role"], "user")
        self.assertEqual(payload["items"][1]["role"], "assistant")

    def test_get_chat_messages_returns_empty_for_unknown(self) -> None:
        with patch("app.api.v1.endpoints.chat.get_chat_service", return_value=self.chat_service):
            response = self.client.get("/api/v1/chats/nonexistent/messages")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["items"], [])

    def test_delete_chat_returns_204_for_existing(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "hello")
        with patch("app.api.v1.endpoints.chat.get_chat_service", return_value=self.chat_service):
            response = self.client.delete("/api/v1/chats/chat-1")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.repo.get_chat_messages("chat-1"), [])

    def test_delete_chat_returns_404_for_missing(self) -> None:
        with patch("app.api.v1.endpoints.chat.get_chat_service", return_value=self.chat_service):
            response = self.client.delete("/api/v1/chats/nonexistent")
        self.assertEqual(response.status_code, 404)


class FileUploadEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)
        self.settings = Settings(
            data_dir=self.base_path / "data",
            raw_dir=self.base_path / "data" / "raw",
            processed_dir=self.base_path / "data" / "processed",
            repository_file=self.base_path / "data" / "processed" / "repository.json",
            max_upload_size_mb=1,
            allowed_upload_extensions=[".pdf", ".txt"],
        )
        self.repo = JsonRepository(self.settings)
        self.storage = LocalFileStorage(self.settings)
        self.service = DocumentService(self.repo, self.storage)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_upload_rejects_oversized_file(self) -> None:
        from io import BytesIO
        oversized = BytesIO(b"x" * (2 * 1024 * 1024))
        with patch("app.api.v1.endpoints.files.get_document_service", return_value=self.service), \
             patch("app.api.v1.endpoints.files.get_settings", return_value=self.settings):
            response = self.client.post(
                "/api/v1/files",
                files={"files": ("large.pdf", oversized, "application/pdf")},
            )
        self.assertEqual(response.status_code, 413)

    def test_upload_rejects_invalid_extension(self) -> None:
        from io import BytesIO
        data = BytesIO(b"small content")
        with patch("app.api.v1.endpoints.files.get_document_service", return_value=self.service), \
             patch("app.api.v1.endpoints.files.get_settings", return_value=self.settings):
            response = self.client.post(
                "/api/v1/files",
                files={"files": ("virus.exe", data, "application/octet-stream")},
            )
        self.assertEqual(response.status_code, 400)

    def test_upload_accepts_valid_file(self) -> None:
        from io import BytesIO
        data = BytesIO(b"small content")
        with patch("app.api.v1.endpoints.files.get_document_service", return_value=self.service), \
             patch("app.api.v1.endpoints.files.get_settings", return_value=self.settings):
            response = self.client.post(
                "/api/v1/files",
                files={"files": ("valid.pdf", data, "application/pdf")},
            )
        self.assertEqual(response.status_code, 201)


if __name__ == "__main__":
    unittest.main()
