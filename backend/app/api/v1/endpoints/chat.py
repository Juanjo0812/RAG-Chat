from fastapi import APIRouter, status
from fastapi.responses import StreamingResponse

from app.core.errors import not_found
from app.models.schemas import (
    ChatListResponse,
    ChatMessageListResponse,
    ChatRequest,
    RetrievalDebugResponse,
)
from app.services.dependencies import get_chat_service


router = APIRouter()


@router.get("/chats", response_model=ChatListResponse)
async def list_chats() -> ChatListResponse:
    service = get_chat_service()
    return service.list_chats()


@router.get("/chats/{chat_id}/messages", response_model=ChatMessageListResponse)
async def get_chat_messages(chat_id: str) -> ChatMessageListResponse:
    service = get_chat_service()
    return service.get_chat_messages(chat_id)


@router.delete("/chats/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(chat_id: str) -> None:
    service = get_chat_service()
    if not service.delete_chat(chat_id):
        raise not_found(f"Chat {chat_id} not found.")


@router.post("/chat/messages/stream")
async def stream_chat(payload: ChatRequest) -> StreamingResponse:
    service = get_chat_service()
    service.validate_request(payload)
    return StreamingResponse(
        service.stream_chat(payload),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/chat/retrieval-debug", response_model=RetrievalDebugResponse)
async def retrieval_debug(payload: ChatRequest) -> RetrievalDebugResponse:
    service = get_chat_service()
    service.validate_request(payload)
    return service.debug_retrieval(payload)
