"""모듈 내용에 대한 BM25 인덱스 (plan.md §6-3)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from rank_bm25 import BM25Okapi


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[\w가-힣]+", text.lower())


@dataclass
class ModuleCorpusEntry:
    key: str
    kind: str
    tokens: list[str]


class BM25Index:
    def __init__(self, entries: list[ModuleCorpusEntry]) -> None:
        self.entries = entries
        self._bm25 = BM25Okapi([e.tokens for e in entries]) if entries else None

    def score(self, query: str) -> dict[str, float]:
        if not self._bm25 or not self.entries:
            return {}
        q = _tokenize(query)
        if not q:
            return {}
        raw = self._bm25.get_scores(q)
        return {self.entries[i].key: float(raw[i]) for i in range(len(self.entries))}


def build_index(modules: list[dict]) -> BM25Index:
    entries: list[ModuleCorpusEntry] = []
    for m in modules:
        tokens = _tokenize(
            " ".join(
                [
                    m.get("name", ""),
                    " ".join(m.get("tags", [])),
                    " ".join(m.get("aliases", [])),
                    m.get("content", ""),
                ]
            )
        )
        entries.append(
            ModuleCorpusEntry(key=m["key"], kind=m.get("kind", "rule"), tokens=tokens)
        )
    return BM25Index(entries)
