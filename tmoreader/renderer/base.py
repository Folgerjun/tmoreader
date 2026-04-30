from __future__ import annotations

from dataclasses import dataclass
from typing import List

from rich.console import RenderableType


@dataclass
class RenderContext:
    width: int = 70
    page_lines: int = 22
    lang: str = "java"
    theme: str = "monokai"
    show_line_numbers: bool = True
    book_title: str = ""
    chapter_title: str = ""
    page_index: int = 0
    total_pages: int = 0
    inject_fake_code: bool = False


class BaseRenderer:
    name: str = "base"

    def __init__(self, ctx: RenderContext):
        self.ctx = ctx

    def render(self, paragraphs: List[str]) -> RenderableType:
        raise NotImplementedError
