"""OpenAI: summary, теги, сводка за период, ответ в диалоге."""
from typing import List, Tuple

from openai import OpenAI
from config import OPENAI_API_KEY
from log_helper import get_log

log = get_log()
_openai_client: OpenAI | None = None


def _client():
    global _openai_client
    if _openai_client is None:
        _openai_client = OpenAI(api_key=OPENAI_API_KEY)
    return _openai_client


def generate_summary_and_tags(text: str) -> Tuple[str, str]:
    """Вернуть (summary, tags). tags — строка вида '#тег1, #тег2'."""
    if not text or not text.strip():
        return "(пусто)", ""
    text = text.strip()[:12000]
    log.info("Запрос к LLM: генерация summary и тегов")
    try:
        r = _client().chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": """Ты помощник для архива заметок. Ответь СТРОГО в формате:
SUMMARY: одна-две короткие предложения, суть заметки.
TAGS: 2-5 тегов через запятую, каждый тег начинается с #, на русском или английском по смыслу."""},
                {"role": "user", "content": text},
            ],
            max_tokens=300,
        )
        out = (r.choices[0].message.content or "").strip()
        summary = "(без резюме)"
        tags = ""
        for line in out.split("\n"):
            line = line.strip()
            if line.upper().startswith("SUMMARY:"):
                summary = line.split(":", 1)[1].strip()
            elif line.upper().startswith("TAGS:"):
                tags = line.split(":", 1)[1].strip()
        return summary or "(без резюме)", tags or ""
    except Exception as e:
        log.info("Ошибка LLM при генерации summary/tags: %s", e)
        summary = text[:200] + ("…" if len(text) > 200 else "")
        return summary, ""


def generate_weekly_summary(summaries_and_tags: List[Tuple[str, str]]) -> str:
    """По списку (summary, tags) сформировать текстовый обзор за период."""
    if not summaries_and_tags:
        return "За выбранный период заметок нет."
    log.info("Запрос к LLM: сводка за период (%s заметок)", len(summaries_and_tags))
    lines = []
    for i, (s, t) in enumerate(summaries_and_tags, 1):
        lines.append(f"{i}. {s} | Теги: {t}")
    text = "\n".join(lines)
    try:
        r = _client().chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": """Дай краткий обзор по списку заметок за период: основные темы, доминирующие теги, возможные идеи или следующие шаги. Пиши по-русски, лаконично."""},
                {"role": "user", "content": text},
            ],
            max_tokens=600,
        )
        return (r.choices[0].message.content or "").strip() or "Не удалось сформировать сводку."
    except Exception as e:
        log.info("Ошибка LLM при генерации сводки: %s", e)
        return "Сводку сформировать не удалось (ошибка API)."


def generate_dialogue_reply(
    history: List[dict],
    relevant_notes: List[str],
    user_message: str,
) -> str:
    """Ответ в диалоге: контекст = история + релевантные заметки из архива."""
    notes_block = ""
    if relevant_notes:
        notes_block = "Релевантные заметки из архива пользователя:\n" + "\n".join(relevant_notes) + "\n\n"
    system_content = (
        "Ты MindVault — помощник по личному архиву мыслей и идей. "
        "У тебя есть: 1) последние сообщения диалога выше, 2) блок релевантных заметок из архива (если есть). "
        "Опирайся на заметки, когда они подходят к вопросу; если в заметках нет ответа — скажи об этом или ответь из общих знаний. "
        "Отвечай кратко, по-русски."
    )
    if notes_block:
        system_content += "\n\n" + notes_block
    messages = [{"role": "system", "content": system_content}]
    for m in history:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": (user_message or "").strip()})
    log.info("Запрос к LLM: ответ в диалоге (история=%s, заметок=%s)", len(history), len(relevant_notes))
    try:
        r = _client().chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=500,
        )
        return (r.choices[0].message.content or "").strip() or "Не удалось сформировать ответ."
    except Exception as e:
        log.info("Ошибка LLM в диалоге: %s", e)
        return "Ошибка при формировании ответа. Попробуй ещё раз."
