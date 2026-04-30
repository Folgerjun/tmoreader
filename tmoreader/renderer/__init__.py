"""三种伪装风格的渲染器。"""
from __future__ import annotations

from typing import Dict, Type

from .base import BaseRenderer, RenderContext
from .code_style import CodeRenderer
from .log_style import LogRenderer
from .diff_style import DiffRenderer

REGISTRY: Dict[str, Type[BaseRenderer]] = {
    "code": CodeRenderer,
    "log": LogRenderer,
    "diff": DiffRenderer,
}


def get_renderer(name: str, ctx: RenderContext) -> BaseRenderer:
    name = (name or "code").lower()
    if name not in REGISTRY:
        raise ValueError(f"未知风格: {name},可选 {list(REGISTRY)}")
    return REGISTRY[name](ctx)


__all__ = ["BaseRenderer", "RenderContext", "get_renderer", "REGISTRY"]
