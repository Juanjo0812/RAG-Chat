import re
import unicodedata


PROMPT_CATALOG: dict[int, str] = {
    1: "El Arquitecto",
    2: "El Constructor",
    3: "El Detective",
    4: "El Critico",
    5: "El Optimizador",
    6: "El Escudo",
    7: "El Narrador",
}

PROMPT_KEYWORDS: dict[int, tuple[str, ...]] = {
    1: ("arquitecto", "planificacion", "diseno"),
    2: ("constructor", "generacion", "codigo"),
    3: ("detective", "debugging", "errores"),
    4: ("critico", "code review", "review"),
    5: ("optimizador", "refactoring", "rendimiento"),
    6: ("escudo", "testing", "cobertura"),
    7: ("narrador", "documentacion"),
}

KNOWN_PDF_PHRASES: tuple[str, ...] = (
    "MAPA DE LA GUIA",
    "MAPA DE LA GUÍA",
    "Tu flujo de desarrollo",
    "Fase",
    "Prompt listo para usar",
    *PROMPT_CATALOG.values(),
)

SPACED_ALNUM_PATTERN = re.compile(r"\b(?:[A-Za-zÁÉÍÓÚÑáéíóúñ0-9]\s+){2,}[A-Za-zÁÉÍÓÚÑáéíóúñ0-9]\b")
SPACED_NOISE_PATTERN = re.compile(r"\b(?:[A-Za-zÁÉÍÓÚÑáéíóúñ]\s+){2,}[A-Za-zÁÉÍÓÚÑáéíóúñ]\b")
MULTISPACE_PATTERN = re.compile(r"\s+")
NON_ALNUM_PATTERN = re.compile(r"[^a-z0-9#]+")
PROMPT_QUERY_PATTERNS = (
    re.compile(r"(?:prompt|prompts?)\s*(?:numero|n(?:u|ú)mero)?\s*#?\s*0?([1-7])\b", re.IGNORECASE),
    re.compile(r"#\s*0?([1-7])\b", re.IGNORECASE),
)
PROMPT_NUMBER_PATTERN = re.compile(r"\b0?([1-7])\b")


def strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def normalize_whitespace(text: str) -> str:
    return MULTISPACE_PATTERN.sub(" ", text.replace("\u00a0", " ")).strip()


def compact_key(text: str) -> str:
    ascii_text = strip_accents(text).lower()
    return re.sub(r"[^a-z0-9]+", "", ascii_text)


def restore_known_phrases(text: str) -> str:
    restored = text
    for phrase in KNOWN_PDF_PHRASES:
        compact_phrase = compact_key(phrase)
        if not compact_phrase:
            continue
        restored = re.sub(re.escape(compact_phrase), phrase, restored, flags=re.IGNORECASE)
    return restored


def clean_pdf_text(text: str) -> str:
    cleaned = normalize_whitespace(text)
    if not cleaned:
        return ""

    cleaned = SPACED_ALNUM_PATTERN.sub(lambda match: "".join(match.group(0).split()), cleaned)
    cleaned = re.sub(r"(?<=\b\d)\s+(?=\d\b)", "", cleaned)
    cleaned = restore_known_phrases(cleaned)
    return normalize_whitespace(cleaned)


def normalize_for_match(text: str) -> str:
    cleaned = clean_pdf_text(text)
    ascii_text = strip_accents(cleaned).lower()
    return normalize_whitespace(NON_ALNUM_PATTERN.sub(" ", ascii_text))


def has_spaced_character_noise(text: str) -> bool:
    return bool(SPACED_NOISE_PATTERN.search(text))


def is_low_quality_text(text: str) -> bool:
    matches = SPACED_NOISE_PATTERN.findall(text)
    if not matches:
        return False
    noisy_characters = sum(len(match) for match in matches)
    return noisy_characters >= max(20, int(len(text) * 0.1))


def find_prompt_ids(text: str) -> list[int]:
    normalized = normalize_for_match(text)
    compact_text = compact_key(text)
    found: list[int] = []
    for prompt_id, title in PROMPT_CATALOG.items():
        normalized_title = normalize_for_match(title)
        if normalized_title in normalized or compact_key(title) in compact_text:
            found.append(prompt_id)
    return found


def find_prompt_numbers(text: str) -> list[int]:
    cleaned = clean_pdf_text(text)
    return [int(match.group(1)) for match in PROMPT_NUMBER_PATTERN.finditer(cleaned)]


def infer_section_metadata(text: str) -> tuple[int | None, str | None, str | None]:
    normalized = normalize_for_match(text)
    found_ids = list(dict.fromkeys(find_prompt_ids(text)))
    found_numbers = list(dict.fromkeys(find_prompt_numbers(text)))

    if "mapa de la guia" in normalized:
        return None, None, "overview"

    if len(found_ids) == 1:
        prompt_id = found_ids[0]
        return prompt_id, PROMPT_CATALOG[prompt_id], "detail"

    if len(found_ids) >= 3 or (len(found_ids) >= 2 and len(found_numbers) >= 4):
        return None, None, "overview"

    detail_markers = ("fase", "prompt listo para usar", "testing", "refactoring", "debugging", "documentacion")
    if len(found_numbers) == 1 and any(marker in normalized for marker in detail_markers):
        prompt_id = found_numbers[0]
        return prompt_id, PROMPT_CATALOG.get(prompt_id), "detail"

    return None, None, "general"


def detect_prompt_reference(query: str) -> int | None:
    normalized = normalize_for_match(query)
    for pattern in PROMPT_QUERY_PATTERNS:
        match = pattern.search(normalized)
        if match:
            return int(match.group(1))
    return None


def prompt_aliases(prompt_id: int | None, prompt_title: str | None = None) -> set[str]:
    if prompt_id is None:
        return set()
    title = prompt_title or PROMPT_CATALOG.get(prompt_id)
    aliases: set[str] = {str(prompt_id), f"{prompt_id:02d}", f"#{prompt_id}"}
    if title:
        aliases.add(normalize_for_match(title))
    aliases.update(PROMPT_KEYWORDS.get(prompt_id, ()))
    return {alias for alias in aliases if alias}
