"""ChromaDB: долгая память, поиск по смыслу."""
from typing import List, Optional

import chromadb
from chromadb.config import Settings
from config import CHROMA_DB_DIR
from log_helper import get_log

log = get_log()
_client: Optional[chromadb.PersistentClient] = None
COLLECTION_NAME = "mindvault_notes"


def _get_client():
    global _client
    if _client is None:
        CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR), settings=Settings(anonymized_telemetry=False))
        log.info("ChromaDB подключена: %s", CHROMA_DB_DIR)
    return _client


def get_collection():
    return _get_client().get_or_create_collection(COLLECTION_NAME, metadata={"description": "Notes embeddings"})


def add_note(note_id: int, user_id: int, embedding: list[float], summary: str, tags: str, source_type: str):
    """Добавить заметку в векторное хранилище."""
    col = get_collection()
    doc_id = f"u{user_id}_n{note_id}"
    col.upsert(
        ids=[doc_id],
        embeddings=[embedding],
        documents=[summary],
        metadatas=[{"note_id": note_id, "user_id": user_id, "summary": summary[:500], "tags": tags[:500], "source_type": source_type}],
    )
    log.info("Заметка добавлена в ChromaDB, id=%s", note_id)


def search_notes(user_id: int, query_embedding: list[float], top_k: int = 5) -> List[int]:
    """Вернуть список note_id по релевантности (только заметки user_id)."""
    col = get_collection()
    # Chroma фильтрует по where, но мы можем получить больше и отфильтровать по user_id
    result = col.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k * 3, 50),
        where={"user_id": user_id},
    )
    ids = result["ids"][0] if result["ids"] else []
    note_ids = []
    seen = set()
    for doc_id in ids:
        # doc_id = u123_n456
        if doc_id.startswith("u") and "_n" in doc_id:
            try:
                nid = int(doc_id.split("_n")[1])
                if nid not in seen:
                    seen.add(nid)
                    note_ids.append(nid)
                    if len(note_ids) >= top_k:
                        break
            except ValueError:
                continue
    log.info("Поиск по смыслу: найдено %s заметок", len(note_ids))
    return note_ids


def delete_note_from_memory(note_id: int, user_id: int):
    """Удалить заметку из ChromaDB (при удалении из БД)."""
    doc_id = f"u{user_id}_n{note_id}"
    try:
        get_collection().delete(ids=[doc_id])
        log.info("Заметка удалена из ChromaDB, id=%s", note_id)
    except Exception as e:
        log.info("ChromaDB delete: %s", e)
