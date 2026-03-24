from fastapi import APIRouter

from app.api.v1.endpoints import chat, documents, files, ingestions


api_router = APIRouter(prefix="/api/v1")
api_router.include_router(files.router, tags=["Files"])
api_router.include_router(ingestions.router, tags=["Ingestions"])
api_router.include_router(documents.router, tags=["Documents"])
api_router.include_router(chat.router, tags=["Chat"])
