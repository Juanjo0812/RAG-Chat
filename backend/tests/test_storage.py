import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app.core.config import Settings
from app.services.storage import LocalFileStorage


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)
        self.settings = Settings(
            data_dir=self.base_path / "data",
            raw_dir=self.base_path / "data" / "raw",
            processed_dir=self.base_path / "data" / "processed",
            repository_file=self.base_path / "data" / "processed" / "repository.json",
        )
        self.storage = LocalFileStorage(self.settings)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_delete_raw_files_removes_directory(self) -> None:
        doc_dir = self.settings.raw_dir / "doc-1"
        doc_dir.mkdir(parents=True)
        (doc_dir / "source.pdf").write_text("pdf content")
        self.storage.delete_raw_files("doc-1")
        self.assertFalse(doc_dir.exists())

    def test_delete_raw_files_succeeds_when_directory_missing(self) -> None:
        try:
            self.storage.delete_raw_files("nonexistent")
        except Exception as exc:
            self.fail(f"delete_raw_files raised an exception for missing directory: {exc}")


if __name__ == "__main__":
    unittest.main()
