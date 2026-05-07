from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NEXUS RAG API"
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    data_dir: Path = Path(__file__).resolve().parents[2] / "data"
    raw_dir: Path = Path(__file__).resolve().parents[2] / "data" / "raw"
    processed_dir: Path = Path(__file__).resolve().parents[2] / "data" / "processed"
    repository_file: Path = Path(__file__).resolve().parents[2] / "data" / "processed" / "repository.json"

    default_model: str = "groq:llama-3.1-8b-instant"
    max_upload_size_mb: int = 50
    allowed_upload_extensions: list[str] = Field(default_factory=lambda: [".pdf", ".txt", ".md", ".docx"])
    chunk_size: int = 900
    chunk_overlap: int = 150
    retrieval_limit: int = 12
    context_limit: int = 6
    rerank_limit: int = 8
    rrf_k: int = 60

    groq_api_key: str | None = None
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_default_model: str = "llama-3.1-8b-instant"

    openrouter_api_key: str | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_default_model: str = "meta-llama/llama-3.1-8b-instruct:free"
    openrouter_site_url: str | None = None
    openrouter_app_name: str = "NEXUS RAG"

    voyage_api_key: str | None = None
    voyage_base_url: str = "https://api.voyageai.com/v1"
    voyage_embedding_model: str = "voyage-3-lite"
    voyage_rerank_model: str = "rerank-2-lite"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def ensure_directories(self) -> None:
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
