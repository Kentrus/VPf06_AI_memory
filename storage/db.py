"""Работа с SQLite: заметки."""
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from storage.models import Note
from config import DB_PATH
from log_helper import get_log

log = get_log()


def _parse_created_at(value) -> datetime:
    if value is None:
        return datetime.utcnow()
    if isinstance(value, datetime):
        return value
    s = str(value).strip()
    if not s:
        return datetime.utcnow()
    try:
        return datetime.fromisoformat(s.replace(" ", "T", 1))
    except ValueError:
        try:
            return datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return datetime.utcnow()


def get_connection():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(DB_PATH), detect_types=sqlite3.PARSE_DECLTYPES)


def init_db():
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                summary TEXT NOT NULL,
                tags TEXT NOT NULL,
                source_type TEXT NOT NULL,
                file_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        log.info("БД инициализирована: %s", DB_PATH)
    finally:
        conn.close()


def create_note(
    user_id: int,
    content: str,
    summary: str,
    tags: str,
    source_type: str,
    file_path: Optional[str] = None,
) -> int:
    conn = get_connection()
    try:
        cur = conn.execute(
            """INSERT INTO notes (user_id, content, summary, tags, source_type, file_path)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, content, summary, tags, source_type, file_path),
        )
        conn.commit()
        note_id = cur.lastrowid
        log.info("Заметка сохранена в БД, id=%s", note_id)
        return note_id
    finally:
        conn.close()


def get_note_by_id(note_id: int, user_id: int) -> Optional[Note]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, user_id, content, summary, tags, source_type, file_path, created_at FROM notes WHERE id = ? AND user_id = ?",
            (note_id, user_id),
        ).fetchone()
        if not row:
            return None
        return Note(
            id=row[0],
            user_id=row[1],
            content=row[2],
            summary=row[3],
            tags=row[4],
            source_type=row[5],
            file_path=row[6],
            created_at=_parse_created_at(row[7]),
        )
    finally:
        conn.close()


def get_last_notes(user_id: int, limit: int = 5) -> List[Note]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT id, user_id, content, summary, tags, source_type, file_path, created_at
               FROM notes WHERE user_id = ? ORDER BY created_at DESC LIMIT ?""",
            (user_id, limit),
        ).fetchall()
        result = []
        for row in rows:
            result.append(Note(
                id=row[0],
                user_id=row[1],
                content=row[2],
                summary=row[3],
                tags=row[4],
                source_type=row[5],
                file_path=row[6],
                created_at=_parse_created_at(row[7]),
            ))
        return result
    finally:
        conn.close()


def get_notes_for_period(user_id: int, since: datetime) -> List[Note]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT id, user_id, content, summary, tags, source_type, file_path, created_at
               FROM notes WHERE user_id = ? AND created_at >= ? ORDER BY created_at ASC""",
            (user_id, since),
        ).fetchall()
        result = []
        for row in rows:
            result.append(Note(
                id=row[0],
                user_id=row[1],
                content=row[2],
                summary=row[3],
                tags=row[4],
                source_type=row[5],
                file_path=row[6],
                created_at=_parse_created_at(row[7]),
            ))
        return result
    finally:
        conn.close()


def get_notes_by_ids(user_id: int, note_ids: List[int]) -> List[Note]:
    if not note_ids:
        return []
    conn = get_connection()
    try:
        placeholders = ",".join("?" * len(note_ids))
        rows = conn.execute(
            f"""SELECT id, user_id, content, summary, tags, source_type, file_path, created_at
                FROM notes WHERE user_id = ? AND id IN ({placeholders}) ORDER BY created_at DESC""",
            [user_id] + list(note_ids),
        ).fetchall()
        result = []
        for row in rows:
            result.append(Note(
                id=row[0],
                user_id=row[1],
                content=row[2],
                summary=row[3],
                tags=row[4],
                source_type=row[5],
                file_path=row[6],
                created_at=_parse_created_at(row[7]),
            ))
        return result
    finally:
        conn.close()


def delete_note(note_id: int, user_id: int) -> bool:
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM notes WHERE id = ? AND user_id = ?", (note_id, user_id))
        conn.commit()
        deleted = cur.rowcount > 0
        if deleted:
            log.info("Заметка удалена из БД, id=%s", note_id)
        return deleted
    finally:
        conn.close()


def update_note_tags(note_id: int, user_id: int, new_tags: str) -> bool:
    conn = get_connection()
    try:
        cur = conn.execute("UPDATE notes SET tags = ? WHERE id = ? AND user_id = ?", (new_tags, note_id, user_id))
        conn.commit()
        ok = cur.rowcount > 0
        if ok:
            log.info("Теги обновлены для заметки id=%s", note_id)
        return ok
    finally:
        conn.close()
