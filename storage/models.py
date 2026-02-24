"""Структуры данных для заметок."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Note:
    id: int
    user_id: int
    content: str
    summary: str
    tags: str
    source_type: str  # text | file | image
    file_path: Optional[str]
    created_at: datetime

    def to_short_display(self, max_content_len: int = 120) -> str:
        content_preview = (self.content[:max_content_len] + "…") if len(self.content) > max_content_len else self.content
        return f"ID: {self.id} | {self.created_at.strftime('%d.%m.%Y %H:%M')}\n{self.summary}\nТеги: {self.tags}\n— {content_preview}"

    def to_full_display(self) -> str:
        parts = [
            f"🆔 ID: {self.id}",
            f"📅 {self.created_at.strftime('%d.%m.%Y %H:%M')}",
            f"📎 Тип: {self.source_type}",
            f"📝 Резюме: {self.summary}",
            f"# Теги: {self.tags}",
            "---",
            self.content,
        ]
        if self.file_path:
            parts.append(f"\n📁 Файл: {self.file_path}")
        return "\n".join(parts)
