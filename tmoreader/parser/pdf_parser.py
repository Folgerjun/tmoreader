from __future__ import annotations

from pathlib import Path

from ..utils import clean_text, split_paragraphs
from .base import Book


class PdfParser:
    def parse(self, path: Path) -> Book:
        import fitz  # PyMuPDF

        doc = fitz.open(path)
        all_text_parts = []
        chapters = []
        # 使用 PDF 自带 TOC 作为章节
        toc = doc.get_toc(simple=True) or []
        toc_iter = iter(toc)
        next_toc = next(toc_iter, None)

        para_offset = 0
        for page_idx, page in enumerate(doc):
            text = clean_text(page.get_text("text") or "")
            if not text:
                continue
            paras = split_paragraphs(text)
            # 标记 toc
            while next_toc and next_toc[2] - 1 <= page_idx:
                chapters.append((para_offset, str(next_toc[1])))
                next_toc = next(toc_iter, None)
            all_text_parts.extend(paras)
            para_offset = len(all_text_parts)

        title = doc.metadata.get("title") if doc.metadata else None
        doc.close()
        return Book(
            title=title or path.stem,
            paragraphs=all_text_parts,
            chapters=chapters,
            source=path,
        )
