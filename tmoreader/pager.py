"""分页器:把 Book 的段落按宽度/每页行数切分。"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

from .parser import Book
from .utils import wrap_by_width


@dataclass
class Page:
    index: int
    paragraphs: List[str]
    chapter_title: str = ""


def paginate(book: Book, width: int, page_lines: int) -> List[Page]:
    pages: List[Page] = []
    cur: List[str] = []
    cur_lines = 0
    # 按段落首索引 -> 章节名
    chap_map = dict(book.chapters)
    cur_chapter = ""

    def flush():
        nonlocal cur, cur_lines
        if cur:
            pages.append(Page(index=len(pages), paragraphs=cur, chapter_title=cur_chapter))
            cur = []
            cur_lines = 0

    for i, para in enumerate(book.paragraphs):
        if i in chap_map:
            flush()
            cur_chapter = chap_map[i]
        wrapped_n = max(1, len(wrap_by_width(para, width)))
        # 注释/method wrap 大约多占 4 行
        cost = wrapped_n + 4
        if cur and cur_lines + cost > page_lines:
            flush()
        cur.append(para)
        cur_lines += cost

    flush()
    if not pages:
        pages.append(Page(index=0, paragraphs=[""], chapter_title=""))
    return pages
