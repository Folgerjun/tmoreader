"""伪代码注释风格:把正文塞进 Java/Python/Go 注释。"""
from __future__ import annotations

import random
from typing import List

from rich.syntax import Syntax
from rich.console import RenderableType

from ..utils import wrap_by_width
from .base import BaseRenderer, RenderContext


# 不同语言注释模板 (header, line_prefix, footer, method_open, method_close)
LANG_TEMPLATES = {
    "java": {
        "block": ("/**", " * ", " */"),
        "wrap": "private void {name}() {{\n    log.debug(\"reading...\");\n}}",
        "ext": "java",
    },
    "kotlin": {
        "block": ("/**", " * ", " */"),
        "wrap": "private fun {name}() {{\n    log.debug(\"reading...\")\n}}",
        "ext": "kotlin",
    },
    "go": {
        "block": ("/*", " * ", " */"),
        "wrap": "func {name}() {{\n    log.Debug(\"reading...\")\n}}",
        "ext": "go",
    },
    "python": {
        "block": ('"""', "", '"""'),
        "wrap": "def {name}():\n    logger.debug('reading...')",
        "ext": "python",
    },
    "typescript": {
        "block": ("/**", " * ", " */"),
        "wrap": "function {name}(): void {{\n    console.debug('reading...');\n}}",
        "ext": "typescript",
    },
    "rust": {
        "block": ("///", "/// ", "///"),
        "wrap": "fn {name}() {{\n    log::debug!(\"reading...\");\n}}",
        "ext": "rust",
    },
}


FAKE_SNIPPETS_JAVA = [
    "if (cache.contains(key)) return cache.get(key);",
    "Optional.ofNullable(user).map(User::getName).orElse(\"\");",
    "log.info(\"processing batch={}\", batch.size());",
    "throw new IllegalStateException(\"unreachable\");",
    "return CompletableFuture.completedFuture(result);",
]


def _safe_method_name(idx: int, chapter: str) -> str:
    base = "".join(c for c in (chapter or "chapter") if c.isalnum())[:24]
    if not base:
        base = "chapter"
    if base[0].isdigit():
        base = "_" + base
    return f"{base}_p{idx:04d}"


class CodeRenderer(BaseRenderer):
    name = "code"

    def render(self, paragraphs: List[str]) -> RenderableType:
        ctx = self.ctx
        tpl = LANG_TEMPLATES.get(ctx.lang, LANG_TEMPLATES["java"])
        header, prefix, footer = tpl["block"]

        lines: List[str] = []
        # 顶部假 import / package
        if ctx.lang in ("java", "kotlin"):
            lines.append(f"package com.duliday.reader.chapter;")
            lines.append("")
            lines.append("import lombok.extern.slf4j.Slf4j;")
            lines.append("import java.util.*;")
            lines.append("")
            lines.append("@Slf4j")
            lines.append(f"public class Chapter {{")
        elif ctx.lang == "python":
            lines.append("import logging")
            lines.append("logger = logging.getLogger(__name__)")
            lines.append("")
        elif ctx.lang == "go":
            lines.append("package reader")
            lines.append("")
            lines.append('import "log"')
            lines.append("")
        elif ctx.lang == "typescript":
            lines.append("import { Logger } from './logger';")
            lines.append("const log = new Logger('chapter');")
            lines.append("")
        elif ctx.lang == "rust":
            lines.append("use log;")
            lines.append("")

        rng = random.Random(ctx.page_index * 9301 + 49297)

        for i, para in enumerate(paragraphs):
            wrapped = wrap_by_width(para, ctx.width)
            lines.append(header)
            for w in wrapped:
                if prefix:
                    lines.append(f"{prefix}{w}")
                else:
                    lines.append(w)
            lines.append(footer)
            method = tpl["wrap"].format(name=_safe_method_name(i, ctx.chapter_title))
            for ml in method.splitlines():
                lines.append(("    " + ml) if ctx.lang in ("java", "kotlin") else ml)
            # 偶尔注入真代码
            if ctx.inject_fake_code and ctx.lang in ("java", "kotlin") and rng.random() < 0.4:
                lines.append("    " + rng.choice(FAKE_SNIPPETS_JAVA))
            lines.append("")

        if ctx.lang in ("java", "kotlin"):
            lines.append("}")

        code = "\n".join(lines)
        ext = tpl["ext"]
        return Syntax(
            code,
            ext,
            theme=ctx.theme,
            line_numbers=ctx.show_line_numbers,
            word_wrap=False,
            background_color="default",
        )
