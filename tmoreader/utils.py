"""通用工具:文本清洗、按宽度折行、东亚宽字符处理。"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from pathlib import Path
from typing import Iterable, List

_WS_RE = re.compile(r"[ \t\u3000]+")
_MULTI_NL_RE = re.compile(r"\n{3,}")


def display_width(ch: str) -> int:
    """返回字符在终端的显示宽度 (CJK 全角=2,其余=1)。"""
    if not ch:
        return 0
    if unicodedata.east_asian_width(ch) in ("F", "W"):
        return 2
    return 1


def str_width(s: str) -> int:
    return sum(display_width(c) for c in s)


def wrap_by_width(text: str, width: int) -> List[str]:
    """按显示宽度折行,保留段落 (空行) 边界。CJK 友好。"""
    if width <= 4:
        width = 60
    lines: List[str] = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        cur = ""
        cur_w = 0
        for ch in paragraph:
            w = display_width(ch)
            if cur_w + w > width:
                lines.append(cur)
                cur = ch
                cur_w = w
            else:
                cur += ch
                cur_w += w
        if cur:
            lines.append(cur)
    return lines


def clean_text(text: str) -> str:
    """清洗 PDF/EPUB 抽出的脏文本。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # 折断换行修复:中文段中孤立 \n 变空格
    text = re.sub(r"(?<=[\u4e00-\u9fff,，。；：、])\n(?=[\u4e00-\u9fff])", "", text)
    # 去多余空白
    text = _WS_RE.sub(" ", text)
    text = _MULTI_NL_RE.sub("\n\n", text)
    return text.strip()


def split_paragraphs(text: str) -> List[str]:
    parts = [p.strip() for p in re.split(r"\n\s*\n", text)]
    return [p for p in parts if p]


def file_hash(path: Path) -> str:
    h = hashlib.md5()
    h.update(str(path.resolve()).encode("utf-8"))
    try:
        st = path.stat()
        h.update(str(st.st_size).encode())
    except OSError:
        pass
    return h.hexdigest()[:16]


def chunked(iterable: Iterable, size: int):
    buf = []
    for x in iterable:
        buf.append(x)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf
