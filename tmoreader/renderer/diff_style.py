"""伪 git diff 风格。"""
from __future__ import annotations

import random
from typing import List

from rich.text import Text
from rich.console import RenderableType

from ..utils import wrap_by_width
from .base import BaseRenderer


class DiffRenderer:
    name = "diff"

    def __init__(self, ctx):
        self.ctx = ctx

    def render(self, paragraphs: List[str]) -> RenderableType:
        ctx = self.ctx
        rng = random.Random(ctx.page_index * 7919 + 17)
        out = Text()

        # diff 头
        fname = "src/main/java/Chapter.java"
        out.append(f"diff --git a/{fname} b/{fname}\n", style="bold white")
        out.append("index 3a1f2bc..e9c0a47 100644\n", style="grey58")
        out.append(f"--- a/{fname}\n", style="red")
        out.append(f"+++ b/{fname}\n", style="green")

        line_no = 100 + ctx.page_index * 30
        for para in paragraphs:
            wrapped = wrap_by_width(para, ctx.width)
            block_len = len(wrapped) + 2
            out.append(
                f"@@ -{line_no},{block_len} +{line_no},{block_len + 1} @@ ",
                style="cyan",
            )
            out.append(
                f"chapter_{ctx.page_index:03d}_{rng.randint(1, 99):02d}\n",
                style="bold magenta",
            )
            # 上下文行
            out.append(" {\n", style="grey70")
            for w in wrapped:
                # 80% 是新增行,20% 偶尔显示删除作为干扰
                if rng.random() < 0.15:
                    out.append("- ", style="bold red")
                    out.append("// TODO: review this paragraph\n", style="red")
                    out.append("+ ", style="bold green")
                    out.append(w + "\n", style="green")
                else:
                    out.append("+ ", style="bold green")
                    out.append(w + "\n", style="green")
            out.append(" }\n", style="grey70")
            line_no += block_len + 2

        return out
