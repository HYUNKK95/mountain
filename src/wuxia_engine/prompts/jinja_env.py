"""Jinja2 환경 (plan.md §5)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from ..settings import get_settings


@lru_cache(maxsize=1)
def get_env() -> Environment:
    settings = get_settings()
    prompt_dir: Path = settings.prompt_dir
    return Environment(
        loader=FileSystemLoader(str(prompt_dir)),
        autoescape=False,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
