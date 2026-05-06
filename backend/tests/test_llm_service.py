import unittest
from unittest.mock import MagicMock, patch

from app.core.config import Settings
from app.services.llm import LLMService, SSEError


class LLMServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = Settings(
            data_dir="/tmp",
            raw_dir="/tmp/raw",
            processed_dir="/tmp/processed",
            repository_file="/tmp/repo.json",
            default_model="openrouter:test-model",
            openrouter_api_key="fake-key",
        )
        self.service = LLMService(self.settings)

    def test_stream_answer_raises_sse_error_on_api_failure(self) -> None:
        with patch("app.services.llm.OpenAI") as MockClient:
            mock_client = MagicMock()
            MockClient.return_value = mock_client
            mock_client.chat.completions.create.side_effect = Exception("rate limited")

            gen = self.service.stream_answer(
                model_name=None,
                system_prompt="test",
                history_messages=[],
                user_question="hello",
                context_blocks=[],
                temperature=0.3,
                max_tokens=100,
                citations=[],
                support_level="supported",
                detected_prompt_id=None,
            )

            with self.assertRaises(SSEError) as ctx:
                next(gen)

            self.assertIn("rate limited", str(ctx.exception))

    def test_stream_answer_yields_tokens_on_success(self) -> None:
        with patch("app.services.llm.OpenAI") as MockClient:
            mock_client = MagicMock()
            MockClient.return_value = mock_client

            class MockChoice:
                class MockDelta:
                    content = " hello"
                delta = MockDelta()

            class MockChunk:
                choices = [MockChoice()]

            mock_client.chat.completions.create.return_value = [MockChunk()]

            gen = self.service.stream_answer(
                model_name=None,
                system_prompt="test",
                history_messages=[],
                user_question="hello",
                context_blocks=[],
                temperature=0.3,
                max_tokens=100,
                citations=[],
                support_level="supported",
                detected_prompt_id=None,
            )

            tokens = list(gen)
            self.assertEqual(tokens, [" hello"])


if __name__ == "__main__":
    unittest.main()
