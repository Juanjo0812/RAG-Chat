from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.models.schemas import ChatRequest, RetrievalDebugResponse
from app.services.dependencies import get_chat_service


router = APIRouter()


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
