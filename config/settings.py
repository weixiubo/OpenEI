"""
基础设置模块。

从环境变量加载通用设置，并统一项目目录。
"""

from __future__ import annotations

import os
import site
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)


def _resource_root() -> Path:
    candidates = [PROJECT_ROOT, Path(sys.prefix) / "share" / "openei"]
    if site.USER_BASE:
        candidates.append(Path(site.USER_BASE) / "share" / "openei")
    return next((root for root in candidates if (root / "data" / "actions.csv").is_file()), PROJECT_ROOT)


RESOURCE_ROOT = _resource_root()


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    """项目级基础设置。"""

    project_root: Path = PROJECT_ROOT
    env_file: Path = ENV_FILE
    resource_root: Path = RESOURCE_ROOT
    data_dir: Path = RESOURCE_ROOT / "data"
    docs_dir: Path = PROJECT_ROOT / "docs"
    logs_dir: Path = (PROJECT_ROOT if RESOURCE_ROOT == PROJECT_ROOT else Path.cwd()) / "logs"

    debug: bool = _env_flag("DEBUG", False)
    production: bool = _env_flag("PRODUCTION", False)
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()
    log_to_file: bool = _env_flag("LOG_TO_FILE", False)
    silent_startup: bool = _env_flag("SILENT_STARTUP", False)


settings = Settings()
