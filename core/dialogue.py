"""Короткая память: последние N сообщений диалога (user/assistant) по user_id."""
from collections import deque
from typing import List, Literal

Role = Literal["user", "assistant"]
MAX_MESSAGES = 10

_history: dict[int, deque] = {}
_log = None


def _log_ref():
    global _log
    if _log is None:
        from log_helper import get_log
        _log = get_log()
    return _log


def get_history(user_id: int) -> List[dict]:
    """Вернуть последние сообщения: [{"role": "user"|"assistant", "content": str}, ...]."""
    if user_id not in _history:
        return []
    return list(_history[user_id])


def append(user_id: int, role: Role, content: str) -> None:
    """Добавить сообщение в историю, обрезать до MAX_MESSAGES."""
    if user_id not in _history:
        _history[user_id] = deque(maxlen=MAX_MESSAGES)
    _history[user_id].append({"role": role, "content": (content or "").strip()})
