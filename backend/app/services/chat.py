import json
import logging

from app.core.config import Settings
from app.core.errors import bad_request
from app.models.schemas import (
    ChatFinalResponse,
    ChatListResponse,
    ChatMessageListResponse,
    ChatRequest,
    ChatSessionSummary,
    RetrievalDebugResponse,
)
from app.rag.retrieval import (
    build_citations,
    build_retrieval_debug,
    hybrid_search,
    support_level,
)
from app.rag.text import detect_prompt_reference
from app.services.embedding import EmbeddingService
from app.services.llm import LLMService
from app.services.repository import JsonRepository
from app.services.rerank import RerankService


logger = logging.getLogger(__name__)


def sse_event(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=True)}\n\n"


class ChatService:
    def __init__(
        self,
        *,
        repository: JsonRepository,
        embedding_service: EmbeddingService,
        rerank_service: RerankService,
        llm_service: LLMService,
        settings: Settings,
    ) -> None:
        self.repository = repository
        self.embedding_service = embedding_service
        self.rerank_service = rerank_service
        self.llm_service = llm_service
        self.settings = settings

    def _standalone_query(self, message: str, history: list[dict[str, str]]) -> str:
        recent_user_messages = [item["content"] for item in history if item["role"] == "user"][-2:]
        if len(message.split()) >= 8 or not recent_user_messages:
            return message
        return " ".join([*recent_user_messages, message]).strip()

    def _context_blocks(self, ranked_items: list[dict]) -> list[str]:
        blocks = []
        for index, item in enumerate(ranked_items, start=1):
            page_label = f"page={item.get('page')}" if item.get("page") else "page=na"
            prompt_label = f"prompt_id={item.get('prompt_id'):02d}" if item.get("prompt_id") is not None else "prompt_id=na"
            title_label = f'title="{item.get("prompt_title")}"' if item.get("prompt_title") else 'title="n/a"'
            section_label = f"section_type={item.get('section_type') or 'general'}"
            blocks.append(
                f"[{index}] file={item['file_name']} {page_label} {prompt_label} {title_label} {section_label} chunk={item['chunk_id']}\n{item['text']}"
            )
        return blocks

    def _summarize_results(self, items: list[dict]) -> list[dict]:
        return [
            {
                "chunk_id": item["chunk_id"],
                "page": item.get("page"),
                "prompt_id": item.get("prompt_id"),
                "prompt_title": item.get("prompt_title"),
                "section_type": item.get("section_type"),
                "lexical_score": item.get("lexical_score", 0.0),
                "vector_score": item.get("vector_score", 0.0),
                "rrf_score": item.get("rrf_score", 0.0),
                "rerank_score": item.get("rerank_score", 0.0),
                "snippet": item.get("snippet", "")[:160],
            }
            for item in items
        ]

    def _retrieve(self, payload: ChatRequest) -> tuple[str, int | None, list[dict], list[dict], list[dict], list[dict]]:
        chunks = self.repository.list_chunks(payload.document_ids)
        history_messages = [item.model_dump() for item in payload.history]
        standalone_query = self._standalone_query(payload.message, history_messages)
        detected_prompt_id = detect_prompt_reference(standalone_query)
        query_embedding = self.embedding_service.embed_query(standalone_query)

        lexical_results, vector_results, fused_results = hybrid_search(
            query=standalone_query,
            chunks=chunks,
            limit=self.settings.retrieval_limit,
            rrf_k=self.settings.rrf_k,
            query_embedding=query_embedding,
        )
        ranked_results = self.rerank_service.rerank(
            standalone_query,
            fused_results[: self.settings.rerank_limit],
            self.settings.context_limit,
        )
        if not ranked_results:
            ranked_results = fused_results[: self.settings.context_limit]

        logger.info("retrieval_detected_prompt standalone_query=%r prompt_id=%s", standalone_query, detected_prompt_id)
        logger.info("lexical_top_k=%s", self._summarize_results(lexical_results[: self.settings.context_limit]))
        logger.info("vector_top_k=%s", self._summarize_results(vector_results[: self.settings.context_limit]))
        logger.info("rrf_top_k=%s", self._summarize_results(fused_results[: self.settings.context_limit]))
        logger.info("reranked_top_k=%s", self._summarize_results(ranked_results[: self.settings.context_limit]))

        return standalone_query, detected_prompt_id, lexical_results, vector_results, fused_results, ranked_results

    def list_chats(self) -> ChatListResponse:
        sessions = self.repository.list_chat_sessions()
        items = [ChatSessionSummary.model_validate(session) for session in sessions]
        return ChatListResponse(items=items, total=len(items))

    def get_chat_messages(self, chat_id: str) -> ChatMessageListResponse:
        messages = self.repository.get_chat_messages(chat_id)
        return ChatMessageListResponse(items=messages)

    def delete_chat(self, chat_id: str) -> bool:
        return self.repository.delete_chat_session(chat_id)

    def validate_request(self, payload: ChatRequest) -> None:
        if not payload.document_ids:
            raise bad_request("Select at least one document before asking a question.")
        chunks = self.repository.list_chunks(payload.document_ids)
        if not chunks:
            raise bad_request("No indexed chunks were found for the selected documents.")

    def stream_chat(self, payload: ChatRequest):
        history_messages = [item.model_dump() for item in payload.history]
        standalone_query, detected_prompt_id, _, _, fused_results, ranked_results = self._retrieve(payload)

        citations = build_citations(ranked_results[: self.settings.context_limit])
        support = support_level(ranked_results)
        retrieval_debug = build_retrieval_debug(ranked_results[: self.settings.context_limit])

        yield sse_event(
            "retrieval",
            {
                "standalone_query": standalone_query,
                "citations": [item.model_dump() for item in citations],
                "support_level": support,
                "retrieval_debug": [item.model_dump() for item in retrieval_debug],
            },
        )

        answer_chunks: list[str] = []
        context_blocks = self._context_blocks(ranked_results[: self.settings.context_limit])
        citation_payload = [item.model_dump() for item in citations]
        logger.info("final_context_to_llm=%s", context_blocks)

        try:
            for token in self.llm_service.stream_answer(
                model_name=payload.model,
                system_prompt=payload.settings.system_prompt,
                history_messages=history_messages,
                user_question=payload.message,
                context_blocks=context_blocks,
                temperature=payload.settings.temperature,
                max_tokens=payload.settings.max_tokens,
                citations=citation_payload,
                support_level=support,
                detected_prompt_id=detected_prompt_id,
            ):
                answer_chunks.append(token)
                yield sse_event("token", {"content": token})

            answer = "".join(answer_chunks).strip()
            if not answer:
                answer = self.llm_service.heuristic_answer(payload.message, citation_payload, support)

            if payload.chat_id:
                self.repository.save_chat_message(payload.chat_id, "user", payload.message)
                self.repository.save_chat_message(payload.chat_id, "assistant", answer)

            final = ChatFinalResponse(
                answer=answer,
                citations=citations,
                support_level=support,
                retrieval_debug=retrieval_debug if payload.include_debug else None,
                standalone_query=standalone_query,
            )
            yield sse_event("final", final.model_dump())
        except Exception as exc:
            yield sse_event("error", {"detail": str(exc)})
        finally:
            yield "event: done\ndata: {}\n\n"

    def debug_retrieval(self, payload: ChatRequest) -> RetrievalDebugResponse:
        standalone_query, detected_prompt_id, lexical_results, vector_results, fused_results, ranked_results = self._retrieve(payload)
        support = support_level(ranked_results)
        return RetrievalDebugResponse(
            standalone_query=standalone_query,
            detected_prompt_id=detected_prompt_id,
            lexical=build_retrieval_debug(lexical_results[: self.settings.context_limit]),
            vector=build_retrieval_debug(vector_results[: self.settings.context_limit]),
            fused=build_retrieval_debug(fused_results[: self.settings.context_limit]),
            reranked=build_retrieval_debug(ranked_results[: self.settings.context_limit]),
            support_level=support,
        )
