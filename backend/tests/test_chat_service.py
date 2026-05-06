import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from app.core.config import Settings
from app.models.schemas import ChatRequest
from app.services.chat import ChatService
from app.services.repository import JsonRepository


class ChatServiceTests(unittest.TestCase):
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
        self.embedding_service = MagicMock()
        self.rerank_service = MagicMock()
        self.llm_service = MagicMock()
        self.service = ChatService(
            repository=self.repo,
            embedding_service=self.embedding_service,
            rerank_service=self.rerank_service,
            llm_service=self.llm_service,
            settings=self.settings,
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_list_chats_returns_chat_list_response(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "hello")
        self.repo.save_chat_message("chat-2", "user", "world")
        result = self.service.list_chats()
        self.assertEqual(result.total, 2)
        self.assertEqual(len(result.items), 2)
        self.assertEqual(result.items[0].id, "chat-2")
        self.assertEqual(result.items[1].id, "chat-1")

    def test_list_chats_returns_empty_when_no_sessions(self) -> None:
        result = self.service.list_chats()
        self.assertEqual(result.total, 0)
        self.assertEqual(result.items, [])

    def test_get_chat_messages_returns_message_list_response(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "first")
        self.repo.save_chat_message("chat-1", "assistant", "second")
        result = self.service.get_chat_messages("chat-1")
        self.assertEqual(len(result.items), 2)
        self.assertEqual(result.items[0].role, "user")
        self.assertEqual(result.items[0].content, "first")
        self.assertEqual(result.items[1].role, "assistant")
        self.assertEqual(result.items[1].content, "second")

    def test_get_chat_messages_returns_empty_for_unknown_chat(self) -> None:
        result = self.service.get_chat_messages("nonexistent")
        self.assertEqual(result.items, [])

    def test_delete_chat_returns_true_for_existing(self) -> None:
        self.repo.save_chat_message("chat-1", "user", "hello")
        result = self.service.delete_chat("chat-1")
        self.assertTrue(result)
        self.assertEqual(self.repo.get_chat_messages("chat-1"), [])

    def test_delete_chat_returns_false_for_missing(self) -> None:
        result = self.service.delete_chat("nonexistent")
        self.assertFalse(result)

    def test_stream_chat_yields_error_event_on_llm_failure(self) -> None:
        from app.models.schemas import ChatRequest, ChatSettings

        payload = ChatRequest(
            chat_id=None,
            message="test",
            history=[],
            document_ids=[],
            model=None,
            settings=ChatSettings(),
            include_debug=False,
        )
        self.rerank_service.rerank.return_value = []
        self.llm_service.stream_answer.side_effect = Exception("LLM API error")

        events = list(self.service.stream_chat(payload))

        error_events = [e for e in events if "event: error" in e]
        self.assertEqual(len(error_events), 1)
        self.assertIn("LLM API error", error_events[0])

        done_events = [e for e in events if "event: done" in e]
        self.assertEqual(len(done_events), 1)

    def test_stream_chat_yields_error_event_on_midstream_llm_failure(self) -> None:
        from app.models.schemas import ChatRequest, ChatSettings

        payload = ChatRequest(
            chat_id=None,
            message="test",
            history=[],
            document_ids=[],
            model=None,
            settings=ChatSettings(),
            include_debug=False,
        )
        self.rerank_service.rerank.return_value = []

        def failing_generator():
            yield "partial "
            raise Exception("mid-stream error")

        self.llm_service.stream_answer.return_value = failing_generator()

        events = list(self.service.stream_chat(payload))

        token_events = [e for e in events if "event: token" in e]
        self.assertEqual(len(token_events), 1)
        self.assertIn("partial ", token_events[0])

        error_events = [e for e in events if "event: error" in e]
        self.assertEqual(len(error_events), 1)
        self.assertIn("mid-stream error", error_events[0])

        done_events = [e for e in events if "event: done" in e]
        self.assertEqual(len(done_events), 1)


if __name__ == "__main__":
    unittest.main()
