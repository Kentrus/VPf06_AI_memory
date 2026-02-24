"""Извлечение текста из PDF, DOCX, TXT, MD."""
from pathlib import Path
from typing import Optional

from log_helper import get_log

log = get_log()

# Максимум символов для одной заметки без суммаризации; при превышении — сжимаем через LLM
MAX_CONTENT_LENGTH = 12000


def extract_text(file_path: Path) -> Optional[str]:
    """По расширению выбрать парсер и вернуть текст."""
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(path)
    if suffix == ".docx":
        return _extract_docx(path)
    if suffix in (".txt", ".md"):
        return _extract_txt(path)
    log.info("Неподдерживаемый формат: %s", suffix)
    return None


def _extract_pdf(path: Path) -> Optional[str]:
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(path)
        parts = []
        for page in doc:
            parts.append(page.get_text())
        doc.close()
        text = "\n".join(parts).strip()
        log.info("PDF: извлечено %s символов", len(text))
        return text or None
    except Exception as e:
        log.info("Ошибка извлечения PDF: %s", e)
        return None


def _extract_docx(path: Path) -> Optional[str]:
    try:
        from docx import Document
        doc = Document(path)
        parts = [p.text for p in doc.paragraphs]
        text = "\n".join(parts).strip()
        log.info("DOCX: извлечено %s символов", len(text))
        return text or None
    except Exception as e:
        log.info("Ошибка извлечения DOCX: %s", e)
        return None


def _extract_txt(path: Path) -> Optional[str]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace").strip()
        log.info("TXT: извлечено %s символов", len(text))
        return text or None
    except Exception as e:
        log.info("Ошибка чтения TXT: %s", e)
        return None
