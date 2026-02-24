"""Подготовка текста: обрезка, при необходимости суммаризация длинного контента."""
from core.llm_client import generate_summary_and_tags
from log_helper import get_log

log = get_log()

MAX_FOR_EMBEDDING = 8000


def prepare_content_for_note(raw_text: str, max_len: int = 12000) -> str:
    """Если текст слишком длинный — сжать через LLM до краткого контента для хранения."""
    text = (raw_text or "").strip()
    if not text:
        return ""
    if len(text) <= max_len:
        return text
    log.info("Текст длинный (%s символов), суммаризация для хранения", len(text))
    summary, _ = generate_summary_and_tags(text[:15000])
    return summary + "\n\n[Полный текст обрезан. Резюме выше.]"
