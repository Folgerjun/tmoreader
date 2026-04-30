"""Smoke test — 不依赖 PDF/EPUB,验证渲染器与分页可工作。

运行:
    python -m tests.smoke
"""
from rich.console import Console

from tmoreader.parser import Book
from tmoreader.pager import paginate
from tmoreader.renderer import get_renderer, RenderContext


SAMPLE = [
    "林冲听得说,跳起身来,就壁上拔下那口剑,同那妇人,便奔来酒店里。"
    "胡正卿见不是头,拔步便出门外去了。",
    "那两个一同出酒店来,只见街上人都道:'好大雪!'店小二道:'客官,"
    "天色寒冷,且请回房中坐地。'",
    "Lorem ipsum dolor sit amet, consectetur adipiscing elit. "
    "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.",
]


def main():
    book = Book(title="测试书", paragraphs=SAMPLE * 4, chapters=[(0, "第一回")])
    pages = paginate(book, width=60, page_lines=20)
    console = Console()
    for style in ("code", "log", "diff"):
        ctx = RenderContext(width=60, lang="java", theme="monokai",
                            book_title=book.title, chapter_title="第一回",
                            page_index=0, total_pages=len(pages))
        r = get_renderer(style, ctx)
        console.rule(f"[bold]style = {style}")
        console.print(r.render(pages[0].paragraphs))
    print(f"\nTotal pages: {len(pages)}")


if __name__ == "__main__":
    main()
