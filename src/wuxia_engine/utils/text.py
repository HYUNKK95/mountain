"""텍스트 유틸."""

from __future__ import annotations

import re

SENTENCE_SPLIT = re.compile(r"(?<=[.!?。？！])\s+|(?<=[.!?。？！])$")


def sentence_count(text: str) -> int:
    stripped = text.strip()
    if not stripped:
        return 0
    parts = [p for p in SENTENCE_SPLIT.split(stripped) if p.strip()]
    return len(parts) if parts else 1


def truncate_by_sentences(text: str, max_sentences: int) -> str:
    if max_sentences <= 0:
        return ""
    count = 0
    out: list[str] = []
    for part in SENTENCE_SPLIT.split(text.strip()):
        part = part.strip()
        if not part:
            continue
        out.append(part)
        count += 1
        if count >= max_sentences:
            break
    return " ".join(out)
