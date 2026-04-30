"""阅读进度 / 书签持久化。"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import Dict, List

from .config import STATE_FILE, ensure_dirs


@dataclass
class BookState:
    page: int = 0
    bookmarks: List[int] = field(default_factory=list)
    last_style: str = "code"


def _load_all() -> Dict[str, dict]:
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_all(data: Dict[str, dict]) -> None:
    ensure_dirs()
    STATE_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load(book_id: str) -> BookState:
    data = _load_all().get(book_id) or {}
    return BookState(
        page=int(data.get("page", 0)),
        bookmarks=list(data.get("bookmarks", [])),
        last_style=str(data.get("last_style", "code")),
    )


def save(book_id: str, state: BookState) -> None:
    data = _load_all()
    data[book_id] = asdict(state)
    _save_all(data)
