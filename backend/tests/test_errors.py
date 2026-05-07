import unittest

from fastapi import HTTPException, status

from app.core.errors import payload_too_large


class ErrorsTests(unittest.TestCase):
    def test_payload_too_large_returns_413(self) -> None:
        exc = payload_too_large("File too big")
        self.assertIsInstance(exc, HTTPException)
        self.assertEqual(exc.status_code, status.HTTP_413_CONTENT_TOO_LARGE)
        self.assertEqual(exc.detail, "File too big")

    def test_payload_too_large_default_message(self) -> None:
        exc = payload_too_large("Payload exceeds size limit")
        self.assertEqual(exc.detail, "Payload exceeds size limit")


if __name__ == "__main__":
    unittest.main()
