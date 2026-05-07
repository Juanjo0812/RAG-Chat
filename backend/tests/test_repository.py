import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from app.core.config import Settings
from app.models.schemas import DocumentSummary, StoredChunk
from app.services.repository import JsonRepository


class RepositoryTests(unittest.TestCase):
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

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_delete_document_removes_existing_document(self) -> None:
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
        result = self.repo.delete_document("doc-1")
        self.assertTrue(result)
        self.assertIsNone(self.repo.get_document("doc-1"))

    def test_delete_document_returns_false_for_missing_document(self) -> None:
        result = self.repo.delete_document("nonexistent")
        self.assertFalse(result)

    def test_delete_chunks_by_document_removes_matching_chunks(self) -> None:
        now = datetime.now(timezone.utc)
        chunk1 = StoredChunk(
            id="c1", document_id="doc-1", file_name="a.pdf", text="hello", snippet="hello", created_at=now
        )
        chunk2 = StoredChunk(
            id="c2", document_id="doc-1", file_name="a.pdf", text="world", snippet="world", created_at=now
        )
        chunk3 = StoredChunk(
            id="c3", document_id="doc-2", file_name="b.pdf", text="foo", snippet="foo", created_at=now
        )
        self.repo.replace_chunks("doc-1", [chunk1, chunk2])
        self.repo.replace_chunks("doc-2", [chunk3])
        count = self.repo.delete_chunks_by_document("doc-1")
        self.assertEqual(count, 2)
        remaining = self.repo.list_chunks()
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0].id, "c3")

    def test_delete_chunks_by_document_returns_zero_when_no_match(self) -> None:
        count = self.repo.delete_chunks_by_document("nonexistent")
        self.assertEqual(count, 0)

    def test_list_chat_sessions_returns_sessions_ordered_by_updated_at_desc(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "hello")
        self.repo.save_chat_message("chat-2", "user", "world")
        sessions = self.repo.list_chat_sessions()
        self.assertEqual(len(sessions), 2)
        self.assertEqual(sessions[0]["id"], "chat-2")
        self.assertEqual(sessions[1]["id"], "chat-1")

    def test_list_chat_sessions_respects_limit(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "a")
        self.repo.save_chat_message("chat-2", "user", "b")
        self.repo.save_chat_message("chat-3", "user", "c")
        sessions = self.repo.list_chat_sessions(limit=2)
        self.assertEqual(len(sessions), 2)

    def test_get_chat_messages_returns_messages_in_order(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "first")
        self.repo.save_chat_message("chat-1", "assistant", "second")
        messages = self.repo.get_chat_messages("chat-1")
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0].role, "user")
        self.assertEqual(messages[0].content, "first")
        self.assertEqual(messages[1].role, "assistant")
        self.assertEqual(messages[1].content, "second")

    def test_get_chat_messages_returns_empty_for_unknown_chat(self) -> None:
        messages = self.repo.get_chat_messages("nonexistent")
        self.assertEqual(messages, [])

    def test_delete_chat_session_removes_session_and_messages(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "hello")
        result = self.repo.delete_chat_session("chat-1")
        self.assertTrue(result)
        self.assertEqual(self.repo.get_chat_messages("chat-1"), [])
        sessions = self.repo.list_chat_sessions()
        self.assertEqual(len(sessions), 0)

    def test_delete_chat_session_returns_false_for_missing_chat(self) -> None:
        result = self.repo.delete_chat_session("nonexistent")
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
