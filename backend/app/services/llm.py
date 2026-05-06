from collections.abc import Generator, Iterable

from openai import OpenAI

from app.core.config import Settings


class SSEError(Exception):
    pass


def _word_stream(text: str) -> Generator[str, None, None]:
    for token in text.split():
        yield f"{token} "


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _resolve_provider(self, model_name: str | None) -> tuple[str, str, str | None, dict[str, str]]:
        selected = model_name or self.settings.default_model
        provider, _, model = selected.partition(":")
        if provider == "groq":
            return provider, model or self.settings.groq_default_model, self.settings.groq_api_key, {}
        if provider == "openrouter":
            headers: dict[str, str] = {"X-Title": self.settings.openrouter_app_name}
            if self.settings.openrouter_site_url:
                headers["HTTP-Referer"] = self.settings.openrouter_site_url
            return provider, model or self.settings.openrouter_default_model, self.settings.openrouter_api_key, headers
        return "heuristic", selected, None, {}

    def _client_for(self, provider: str, extra_headers: dict[str, str]) -> OpenAI:
        if provider == "groq":
            return OpenAI(api_key=self.settings.groq_api_key, base_url=self.settings.groq_base_url)
        return OpenAI(
            api_key=self.settings.openrouter_api_key,
            base_url=self.settings.openrouter_base_url,
            default_headers=extra_headers,
        )

    def heuristic_answer(self, question: str, citations: list[dict], support_level: str) -> str:
        if not citations:
            return (
                "No tengo suficiente contexto en los documentos recuperados para responder con confianza. "
                "Prueba con una pregunta mas especifica o sube un documento mas relevante."
            )
        intro = {
            "supported": "Encontre soporte fuerte en las fuentes indexadas.",
            "partial": "Encontre soporte parcial en las fuentes indexadas.",
            "not_supported": "Encontre soporte debil en las fuentes indexadas.",
        }[support_level]
        lines = [intro, f"Question: {question}", ""]
        for item in citations[:3]:
            page_label = f" page {item.get('page')}" if item.get("page") else ""
            lines.append(f"[{item['source_number']}] {item['file_name']}{page_label}: {item['snippet']}")
        lines.append("")
        lines.append("Usa los fragmentos citados como punto de partida y no agregues informacion no soportada.")
        return "\n".join(lines)

    def stream_answer(
        self,
        *,
        model_name: str | None,
        system_prompt: str,
        history_messages: list[dict[str, str]],
        user_question: str,
        context_blocks: Iterable[str],
        temperature: float,
        max_tokens: int,
        citations: list[dict],
        support_level: str,
        detected_prompt_id: int | None,
    ) -> Generator[str, None, None]:
        provider, resolved_model, api_key, extra_headers = self._resolve_provider(model_name)
        context = "\n\n".join(context_blocks)
        if provider == "heuristic" or not api_key:
            answer = self.heuristic_answer(user_question, citations, support_level)
            yield from _word_stream(answer)
            return

        client = self._client_for(provider, extra_headers)
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(history_messages[-6:])
        messages.append(
            {
                "role": "user",
                "content": (
                    f"Question:\n{user_question}\n\n"
                    f"Detected prompt_id target: {detected_prompt_id if detected_prompt_id is not None else 'none'}\n\n"
                    f"Sources:\n{context}\n\n"
                    "Rules:\n"
                    "- Answer only with supported information from the sources.\n"
                    "- Cite sources like [1] [2].\n"
                    "- If a prompt_id target is provided, ONLY use sources whose prompt_id matches that target.\n"
                    "- Never merge content from different prompt_id values.\n"
                    "- If the retrieved sources conflict, answer: 'Evidencia contradictoria entre las fuentes recuperadas.' and cite the conflicting sources.\n"
                    "- If there is not enough grounded context, answer: 'No tengo suficiente contexto en los documentos recuperados para responder con confianza.'\n"
                    "- Prefer sources with section_type=detail over section_type=overview when both exist."
                ),
            }
        )

        try:
            stream = client.chat.completions.create(
                model=resolved_model,
                temperature=temperature,
                max_tokens=max_tokens,
                messages=messages,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content if chunk.choices else None
                if delta:
                    yield delta
        except Exception as exc:
            raise SSEError(str(exc)) from exc
