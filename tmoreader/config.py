"""全局配置 + 用户配置文件。"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

from platformdirs import user_config_dir, user_data_dir

APP_NAME = "tmoreader"

CONFIG_DIR = Path(user_config_dir(APP_NAME, appauthor=False))
DATA_DIR = Path(user_data_dir(APP_NAME, appauthor=False))
CONFIG_FILE = CONFIG_DIR / "config.json"
STATE_FILE = DATA_DIR / "state.json"


@dataclass
class UserConfig:
    style: str = "code"          # code | log | diff
    lang: str = "java"           # 用于 code 风格的伪语言
    theme: str = "monokai"       # rich syntax 主题
    width: int = 70              # 正文折行宽度 (按显示宽度)
    page_lines: int = 22         # 每页正文行数
    show_line_numbers: bool = True
    boss_key: str = "b"
    inject_fake_code: bool = False  # code 风格里随机塞真代码片段

    @classmethod
    def load(cls) -> "UserConfig":
        if CONFIG_FILE.exists():
            try:
                data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})
            except Exception:
                pass
        return cls()

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(
            json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8"
        )


def ensure_dirs() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
