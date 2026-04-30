"""Textual 主应用。"""
from __future__ import annotations

from typing import List, Optional

from rich.console import Group, RenderableType
from rich.text import Text
from rich.panel import Panel
from rich.rule import Rule

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Footer, Static, Input

from .. import state as state_mod
from ..config import UserConfig
from ..pager import Page, paginate
from ..parser import Book
from ..renderer import REGISTRY, RenderContext, get_renderer
from ..utils import file_hash
from .boss import random_boss_screen


class StatusBar(Static):
    pass


class Body(Static):
    pass


class ReaderApp(App):
    CSS = """
    Screen { background: $background; }
    #body { padding: 0 1; height: 1fr; }
    #status { height: 1; background: $boost; color: $text-muted; padding: 0 1; }
    #search { dock: bottom; height: 3; }
    """

    BINDINGS = [
        Binding("j,space,pagedown,right", "next_page", "下一页", show=True),
        Binding("k,pageup,left", "prev_page", "上一页", show=True),
        Binding("g", "first_page", "开头"),
        Binding("G", "last_page", "末尾"),
        Binding("n", "next_chapter", "下章"),
        Binding("p", "prev_chapter", "上章"),
        Binding("1", "set_style('code')", "代码"),
        Binding("2", "set_style('log')", "日志"),
        Binding("3", "set_style('diff')", "diff"),
        Binding("t", "cycle_theme", "主题"),
        Binding("l", "cycle_lang", "语言"),
        Binding("plus,equal", "wider", "+宽"),
        Binding("minus", "narrower", "-宽"),
        Binding("b", "boss", "老板键"),
        Binding("s", "bookmark", "书签"),
        Binding("slash", "search", "搜索"),
        Binding("q,ctrl+c", "quit_save", "退出"),
        Binding("?", "help", "帮助"),
    ]

    THEMES = ["monokai", "one-dark", "github-dark", "dracula", "nord", "vim"]
    LANGS = ["java", "kotlin", "python", "go", "typescript", "rust"]

    def __init__(self, book: Book, cfg: UserConfig, book_id: str):
        super().__init__()
        self.book = book
        self.cfg = cfg
        self.book_id = book_id
        self.bstate = state_mod.load(book_id)
        self.style_name = cfg.style or self.bstate.last_style or "code"
        self.pages: List[Page] = []
        self.cur_page = 0
        self.boss_mode = False
        self._search_query: Optional[str] = None
        self._search_input_active = False
        self._theme_idx = self.THEMES.index(cfg.theme) if cfg.theme in self.THEMES else 0
        self._lang_idx = self.LANGS.index(cfg.lang) if cfg.lang in self.LANGS else 0
        self._repaginate()
        self.cur_page = min(self.bstate.page, len(self.pages) - 1)

    # -------- layout --------
    def compose(self) -> ComposeResult:
        yield Vertical(
            Body("", id="body"),
            StatusBar("", id="status"),
        )
        yield Footer()

    def on_mount(self) -> None:
        self._render()

    # -------- pagination --------
    def _repaginate(self) -> None:
        self.pages = paginate(self.book, self.cfg.width, self.cfg.page_lines)

    def _current_page_obj(self) -> Page:
        self.cur_page = max(0, min(self.cur_page, len(self.pages) - 1))
        return self.pages[self.cur_page]

    def _ctx(self) -> RenderContext:
        page = self._current_page_obj()
        return RenderContext(
            width=self.cfg.width,
            page_lines=self.cfg.page_lines,
            lang=self.cfg.lang,
            theme=self.cfg.theme,
            show_line_numbers=self.cfg.show_line_numbers,
            book_title=self.book.title,
            chapter_title=page.chapter_title,
            page_index=self.cur_page,
            total_pages=len(self.pages),
            inject_fake_code=self.cfg.inject_fake_code,
        )

    # -------- rendering --------
    def _render(self) -> None:
        body: Body = self.query_one("#body", Body)
        status: StatusBar = self.query_one("#status", StatusBar)

        if self.boss_mode:
            body.update(random_boss_screen())
            status.update("● BUILD MODE  -  press [b] to resume")
            return

        ctx = self._ctx()
        page = self._current_page_obj()
        renderer = get_renderer(self.style_name, ctx)
        renderable: RenderableType = renderer.render(page.paragraphs)

        if self._search_query:
            # 简单标题提示;高亮交给视觉留意
            renderable = Group(
                Text(f"// search: {self._search_query!r}", style="italic yellow"),
                renderable,
            )

        body.update(renderable)

        bookmark_mark = "★" if self.cur_page in self.bstate.bookmarks else " "
        chap = page.chapter_title or "-"
        status.update(
            f"{bookmark_mark} {self.book.title}  ┃  {chap}  ┃  "
            f"page {self.cur_page + 1}/{len(self.pages)}  "
            f"({(self.cur_page + 1) * 100 // max(1, len(self.pages))}%)  ┃  "
            f"style={self.style_name} lang={self.cfg.lang} theme={self.cfg.theme} "
            f"width={self.cfg.width}"
        )

    # -------- actions --------
    def action_next_page(self) -> None:
        if self.cur_page < len(self.pages) - 1:
            self.cur_page += 1
            self._render()

    def action_prev_page(self) -> None:
        if self.cur_page > 0:
            self.cur_page -= 1
            self._render()

    def action_first_page(self) -> None:
        self.cur_page = 0
        self._render()

    def action_last_page(self) -> None:
        self.cur_page = len(self.pages) - 1
        self._render()

    def action_next_chapter(self) -> None:
        # 找到下一个章节首段所在 page
        target_para = None
        cur_para_first = sum(len(p.paragraphs) for p in self.pages[: self.cur_page])
        for para_idx, _ in self.book.chapters:
            if para_idx > cur_para_first:
                target_para = para_idx
                break
        if target_para is None:
            return
        running = 0
        for i, p in enumerate(self.pages):
            if running + len(p.paragraphs) > target_para:
                self.cur_page = i
                break
            running += len(p.paragraphs)
        self._render()

    def action_prev_chapter(self) -> None:
        cur_para_first = sum(len(p.paragraphs) for p in self.pages[: self.cur_page])
        target = 0
        for para_idx, _ in self.book.chapters:
            if para_idx < cur_para_first:
                target = para_idx
            else:
                break
        running = 0
        for i, p in enumerate(self.pages):
            if running + len(p.paragraphs) > target:
                self.cur_page = i
                break
            running += len(p.paragraphs)
        self._render()

    def action_set_style(self, name: str) -> None:
        if name in REGISTRY:
            self.style_name = name
            self.cfg.style = name
            self._render()

    def action_cycle_theme(self) -> None:
        self._theme_idx = (self._theme_idx + 1) % len(self.THEMES)
        self.cfg.theme = self.THEMES[self._theme_idx]
        self._render()

    def action_cycle_lang(self) -> None:
        self._lang_idx = (self._lang_idx + 1) % len(self.LANGS)
        self.cfg.lang = self.LANGS[self._lang_idx]
        self._render()

    def action_wider(self) -> None:
        self.cfg.width = min(160, self.cfg.width + 4)
        self._repaginate()
        self._render()

    def action_narrower(self) -> None:
        self.cfg.width = max(30, self.cfg.width - 4)
        self._repaginate()
        self._render()

    def action_boss(self) -> None:
        self.boss_mode = not self.boss_mode
        self._render()

    def action_bookmark(self) -> None:
        if self.cur_page in self.bstate.bookmarks:
            self.bstate.bookmarks.remove(self.cur_page)
        else:
            self.bstate.bookmarks.append(self.cur_page)
            self.bstate.bookmarks.sort()
        self._save_state()
        self._render()

    def action_search(self) -> None:
        # 在 status 行收一个简单输入
        self.push_screen(SearchScreen(self))

    def perform_search(self, query: str) -> None:
        if not query:
            return
        self._search_query = query
        # 找到下一个匹配的 page
        start = self.cur_page + 1
        n = len(self.pages)
        for offset in range(n):
            idx = (start + offset) % n
            if any(query in para for para in self.pages[idx].paragraphs):
                self.cur_page = idx
                break
        self._render()

    def action_quit_save(self) -> None:
        self._save_state()
        self.exit()

    def action_help(self) -> None:
        self.push_screen(HelpScreen())

    # -------- persistence --------
    def _save_state(self) -> None:
        self.bstate.page = self.cur_page
        self.bstate.last_style = self.style_name
        state_mod.save(self.book_id, self.bstate)
        try:
            self.cfg.save()
        except Exception:
            pass


# ---------------- aux screens ----------------


class SearchScreen(ModalScreen):
    CSS = """
    SearchScreen { align: center middle; }
    #search-box { width: 60%; height: auto; border: round $accent; padding: 1; }
    """

    def __init__(self, parent_app: ReaderApp):
        super().__init__()
        self.parent_app = parent_app

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("// search:", id="search-label"),
            Input(placeholder="输入关键字回车搜索", id="search-input"),
            id="search-box",
        )

    def on_mount(self) -> None:
        self.query_one("#search-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        q = event.value.strip()
        self.dismiss()
        if q:
            self.parent_app.perform_search(q)


HELP_TEXT = """\
[bold]tmoreader 快捷键[/bold]

  j / Space / PgDn / →    下一页
  k / PgUp / ←            上一页
  g / G                   跳到开头 / 末尾
  n / p                   下一章 / 上一章
  1 / 2 / 3               切换风格 (code / log / diff)
  t                       切换语法主题
  l                       切换伪装语言 (java/kotlin/python/...)
  + / -                   增减页面宽度
  b                       老板键 (假构建输出)
  s                       书签当前页
  /                       搜索
  ?                       帮助
  q                       保存进度并退出
"""


class HelpScreen(ModalScreen):
    CSS = """
    HelpScreen { align: center middle; }
    #help-box { width: 70%; border: round $accent; padding: 1 2; }
    """
    BINDINGS = [Binding("escape,q,?,space,enter", "app.pop_screen", "关闭")]

    def compose(self) -> ComposeResult:
        yield Vertical(Static(HELP_TEXT, id="help"), id="help-box")
