from __future__ import annotations

from pathlib import Path

from ..utils import clean_text, split_paragraphs
from .base import Book


class TxtParser:
    def parse(self, path: Path) -> Book:
        # 兼容常见编码
        for enc in ("utf-8", "gb18030", "utf-16", "latin-1"):
            try:
                raw = path.read_text(encoding=enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            raw = path.read_bytes().decode("utf-8", errors="replace")

        text = clean_text(raw)
        paras = split_paragraphs(text)
        return Book(title=path.stem, paragraphs=paras, source=path)
