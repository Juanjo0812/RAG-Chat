import unittest

from app.core.config import Settings


class ConfigTests(unittest.TestCase):
    def test_settings_has_max_upload_size_mb_default(self) -> None:
        settings = Settings()
        self.assertEqual(settings.max_upload_size_mb, 50)

    def test_settings_has_allowed_upload_extensions_default(self) -> None:
        settings = Settings()
        self.assertIsInstance(settings.allowed_upload_extensions, list)
        self.assertIn(".pdf", settings.allowed_upload_extensions)


if __name__ == "__main__":
    unittest.main()
