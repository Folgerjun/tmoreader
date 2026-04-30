"""命令行入口。"""
from __future__ import annotations

import sys
from pathlib import Path

import click

from .config import UserConfig, ensure_dirs
from .parser import load_book
from .ui.app import ReaderApp
from .utils import file_hash


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("book", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--style", type=click.Choice(["code", "log", "diff"]), default=None,
              help="伪装风格 (默认读取上次)")
@click.option("--lang", type=click.Choice(["java", "kotlin", "python", "go", "typescript", "rust"]),
              default=None, help="code 风格使用的伪语言")
@click.option("--theme", default=None, help="rich syntax 主题,如 monokai / one-dark / dracula")
@click.option("--width", type=int, default=None, help="正文折行宽度 (按显示宽度)")
@click.option("--page-lines", type=int, default=None, help="每页行数")
@click.option("--no-line-numbers", is_flag=True, help="code 风格不显示行号")
@click.option("--inject-fake-code", is_flag=True, help="code 风格随机插入假代码片段")
@click.option("--start-page", type=int, default=None, help="跳转到指定页 (1-based)")
def main(book: Path, style, lang, theme, width, page_lines, no_line_numbers,
         inject_fake_code, start_page):
    """终端摸鱼阅读器:在终端里伪装成代码/日志/diff 阅读 PDF / EPUB / TXT。"""
    ensure_dirs()
    cfg = UserConfig.load()
    if style: cfg.style = style
    if lang: cfg.lang = lang
    if theme: cfg.theme = theme
    if width: cfg.width = width
    if page_lines: cfg.page_lines = page_lines
    if no_line_numbers: cfg.show_line_numbers = False
    if inject_fake_code: cfg.inject_fake_code = True

    click.echo(f"loading {book.name} ...", err=True)
    try:
        b = load_book(book)
    except Exception as e:
        click.echo(f"解析失败: {e}", err=True)
        sys.exit(1)

    if not b.paragraphs:
        click.echo("书籍内容为空 (或解析未抽到文本)。", err=True)
        sys.exit(2)

    book_id = file_hash(book)
    app = ReaderApp(b, cfg, book_id)
    if start_page:
        app.cur_page = max(0, start_page - 1)
    app.run()


if __name__ == "__main__":
    main()
