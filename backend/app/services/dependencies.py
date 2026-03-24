from functools import lru_cache

from app.core.config import get_settings
from app.services.chat import ChatService
from app.services.documents import DocumentService
from app.services.embedding import EmbeddingService
from app.services.ingestion import IngestionService
from app.services.llm import LLMService
from app.services.repository import JsonRepository
from app.services.rerank import RerankService
from app.services.storage import LocalFileStorage


@lru_cache
def get_repository() -> JsonRepository:
    settings = get_settings()
    return JsonRepository(settings)


@lru_cache
def get_storage() -> LocalFileStorage:
    return LocalFileStorage(get_settings())


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


@lru_cache
def get_rerank_service() -> RerankService:
    return RerankService(get_settings())


@lru_cache
def get_llm_service() -> LLMService:
    return LLMService(get_settings())


@lru_cache
def get_document_service() -> DocumentService:
    return DocumentService(get_repository(), get_storage())


@lru_cache
def get_ingestion_service() -> IngestionService:
    return IngestionService(
        repository=get_repository(),
        storage=get_storage(),
        embedding_service=get_embedding_service(),
        settings=get_settings(),
    )


@lru_cache
def get_chat_service() -> ChatService:
    return ChatService(
        repository=get_repository(),
        embedding_service=get_embedding_service(),
        rerank_service=get_rerank_service(),
        llm_service=get_llm_service(),
        settings=get_settings(),
    )
