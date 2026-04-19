"""YAML 유틸."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_yaml_glob(root: Path, pattern: str) -> list[Any]:
    results: list[Any] = []
    for p in sorted(root.glob(pattern)):
        data = load_yaml(p)
        if data is None:
            continue
        results.append(data)
    return results
