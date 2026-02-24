"""Сохранение загруженных файлов на диск."""
import uuid
from pathlib import Path
from typing import Optional

from config import FILES_DIR
from log_helper import get_log

log = get_log()


def save_file(content: bytes, original_name: str, subdir: Optional[str] = None) -> Path:
    """Сохранить файл в FILES_DIR, вернуть путь. subdir: например 'docs' или 'images'."""
    base = FILES_DIR / (subdir or "uploads")
    base.mkdir(parents=True, exist_ok=True)
    ext = Path(original_name).suffix or ""
    unique = f"{uuid.uuid4().hex}{ext}"
    path = base / unique
    path.write_bytes(content)
    log.info("Файл сохранён: %s", path.name)
    return path
