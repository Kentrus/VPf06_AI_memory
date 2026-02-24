"""
Загрузка конфигурации из .env. Все чувствительные данные только здесь.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

# Пути
BASE_DIR = Path(__file__).resolve().parent
FILES_DIR = Path(os.getenv("FILES_DIR", str(BASE_DIR / "files"))).resolve()
DB_PATH = Path(os.getenv("DB_PATH", str(BASE_DIR / "mindvault.db"))).resolve()
CHROMA_DB_DIR = Path(os.getenv("CHROMA_DB_DIR", str(BASE_DIR / "chroma_db"))).resolve()

# Один пользователь: только этот Telegram user_id может пользоваться ботом
_allowed = os.getenv("ALLOWED_USER_ID", "").strip()
ALLOWED_USER_ID = int(_allowed) if _allowed.isdigit() else None


def ensure_dirs():
    """Создать нужные директории при старте."""
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
