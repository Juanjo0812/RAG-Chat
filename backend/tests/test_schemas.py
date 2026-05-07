import unittest
from datetime import datetime, timezone

from app.models.schemas import (
    ChatListResponse,
    ChatMessageListResponse,
    ChatSessionSummary,
    StoredChatMessage,
)


class SchemaTests(unittest.TestCase):
    def test_chat_session_summary_fields(self) -> None:
        now = datetime.now(timezone.utc)
        summary = ChatSessionSummary(id="chat-1", title="Test Chat", updated_at=now)
        self.assertEqual(summary.id, "chat-1")
        self.assertEqual(summary.title, "Test Chat")
        self.assertEqual(summary.updated_at, now)

    def test_chat_session_summary_title_optional(self) -> None:
        now = datetime.now(timezone.utc)
        summary = ChatSessionSummary(id="chat-2", updated_at=now)
        self.assertIsNone(summary.title)

    def test_chat_list_response_structure(self) -> None:
        now = datetime.now(timezone.utc)
        item = ChatSessionSummary(id="chat-1", title="Test", updated_at=now)
        response = ChatListResponse(items=[item], total=1)
        self.assertEqual(len(response.items), 1)
        self.assertEqual(response.total, 1)

    def test_chat_message_list_response_structure(self) -> None:
        now = datetime.now(timezone.utc)
        msg = StoredChatMessage(id="m1", chat_id="c1", role="user", content="hello", created_at=now)
        response = ChatMessageListResponse(items=[msg])
        self.assertEqual(len(response.items), 1)
        self.assertEqual(response.items[0].content, "hello")


if __name__ == "__main__":
    unittest.main()
