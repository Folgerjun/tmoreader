"""伪日志风格:每段正文输出为多行 INFO/DEBUG 日志。"""
from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import List

from rich.text import Text
from rich.console import RenderableType

from ..utils import wrap_by_width
from .base import BaseRenderer


LEVELS = [
    ("INFO ", "bright_green"),
    ("DEBUG", "bright_blue"),
    ("TRACE", "cyan"),
    ("INFO ", "bright_green"),
    ("INFO ", "bright_green"),
    ("WARN ", "yellow"),
]

LOGGERS = [
    "ChapterService",
    "ContentLoader",
    "TextRenderer",
    "PaginationMgr",
    "BookContext",
    "ReaderApp",
    "c.d.r.ChapterService",
    "o.s.web.DispatcherServlet",
]


class LogRenderer:
    name = "log"

    def __init__(self, ctx):
        self.ctx = ctx

    def render(self, paragraphs: List[str]) -> RenderableType:
        ctx = self.ctx
        rng = random.Random(ctx.page_index * 131 + 7)
        ts = datetime.now().replace(microsecond=0) - timedelta(seconds=len(paragraphs) * 4)

        out = Text()
        for para in paragraphs:
            for line in wrap_by_width(para, ctx.width):
                ts += timedelta(milliseconds=rng.randint(20, 800))
                level, color = rng.choice(LEVELS)
                logger = rng.choice(LOGGERS)
                thread = f"main-{rng.randint(1, 8)}"
                out.append(ts.strftime("%Y-%m-%d %H:%M:%S.") + f"{rng.randint(0, 999):03d} ", style="grey50")
                out.append(f"[{level}] ", style=color)
                out.append(f"{thread:<7} ", style="grey42")
                out.append(f"{logger:<28} ", style="bright_magenta")
                out.append("- ", style="grey50")
                out.append(line, style="grey85")
                out.append("\n")
            # 段落间空行 (顺手输出一条假 sql / req)
            ts += timedelta(milliseconds=rng.randint(50, 400))
            if rng.random() < 0.3:
                out.append(ts.strftime("%Y-%m-%d %H:%M:%S.") + f"{rng.randint(0, 999):03d} ", style="grey50")
                out.append("[DEBUG] ", style="bright_blue")
                out.append("main-1  ", style="grey42")
                out.append("o.h.SQL                      ", style="bright_magenta")
                out.append("- select * from chapter where id=? limit 1\n", style="grey62")
        return out
