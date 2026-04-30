"""解析器基类与工厂。"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Protocol


@dataclass
class Book:
    title: str
    paragraphs: List[str] = field(default_factory=list)
    chapters: List[tuple] = field(default_factory=list)  # [(paragraph_index, title)]
    source: Path = field(default_factory=lambda: Path("."))


class BaseParser(Protocol):
    def parse(self, path: Path) -> Book: ...


def load_book(path: Path) -> Book:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        from .pdf_parser import PdfParser
        return PdfParser().parse(path)
    if suffix == ".epub":
        from .epub_parser import EpubParser
        return EpubParser().parse(path)
    if suffix in (".txt", ".md", ""):
        from .txt_parser import TxtParser
        return TxtParser().parse(path)
    raise ValueError(f"不支持的文件类型: {suffix}")
