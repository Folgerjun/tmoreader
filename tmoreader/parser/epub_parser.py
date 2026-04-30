from __future__ import annotations

from pathlib import Path

from ..utils import clean_text, split_paragraphs
from .base import Book


class EpubParser:
    def parse(self, path: Path) -> Book:
        from ebooklib import epub, ITEM_DOCUMENT
        from bs4 import BeautifulSoup

        book = epub.read_epub(str(path))
        paragraphs = []
        chapters = []

        for item in book.get_items_of_type(ITEM_DOCUMENT):
            soup = BeautifulSoup(item.get_content(), "lxml")
            # 章节标题 (取第一个 h1/h2/h3)
            heading = soup.find(["h1", "h2", "h3"])
            if heading and heading.get_text(strip=True):
                chapters.append((len(paragraphs), heading.get_text(strip=True)))
            text = soup.get_text("\n")
            text = clean_text(text)
            for p in split_paragraphs(text):
                paragraphs.append(p)

        title = "Unknown"
        try:
            t = book.get_metadata("DC", "title")
            if t:
                title = t[0][0]
        except Exception:
            pass

        return Book(
            title=title or path.stem,
            paragraphs=paragraphs,
            chapters=chapters,
            source=path,
        )
