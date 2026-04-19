"""금지어 필터 (plan.md T10)."""

from __future__ import annotations

from collections.abc import Iterable


def contains_forbidden(text: str, words: Iterable[str]) -> list[str]:
    """`text`에서 검출된 금지어 목록 반환. 대/소문자 무시."""
    found: list[str] = []
    lowered = text.lower()
    for w in words:
        if not w:
            continue
        if w.lower() in lowered:
            found.append(w)
    return found
