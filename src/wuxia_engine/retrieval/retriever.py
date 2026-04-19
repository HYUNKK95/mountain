"""Retrieval — tag+alias+BM25 점수 결합 Top-K 선택 (plan.md §6-3)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import DictionaryModule, RuleModule
from ..settings import get_settings
from .bm25_index import build_index
from .tag_extractor import StateTags

# 광역 태그(감점 대상)
_BROAD_TAGS = {"전투", "무공", "정파", "사파", "강호"}


@dataclass
class ScoredModule:
    key: str
    kind: str  # rule|dict
    name: str
    tags: list[str]
    aliases: list[str]
    content: str
    priority: int
    score: float
    reason: dict[str, float]


async def _load_all_modules(session: AsyncSession) -> list[dict]:
    out: list[dict] = []
    rules = (await session.execute(select(RuleModule).where(RuleModule.active == True))).scalars().all()  # noqa: E712
    for r in rules:
        out.append(
            {
                "key": r.key,
                "kind": "rule",
                "name": r.name,
                "tags": list(r.tags_json or []),
                "aliases": list(r.aliases_json or []),
                "content": r.content,
                "priority": r.priority,
            }
        )
    dicts = (await session.execute(select(DictionaryModule).where(DictionaryModule.active == True))).scalars().all()  # noqa: E712
    for d in dicts:
        out.append(
            {
                "key": d.key,
                "kind": "dict",
                "name": d.name,
                "tags": list(d.tags_json or []),
                "aliases": list(d.aliases_json or []),
                "content": d.content,
                "priority": 0,
            }
        )
    return out


def _score_modules(
    modules: list[dict],
    tags: StateTags,
    user_input: str,
) -> list[ScoredModule]:
    settings = get_settings()
    flat_tags = set(tags.flat())

    bm25 = build_index(modules)
    bm25_scores = bm25.score(" ".join(list(flat_tags) + [user_input]))

    scored: list[ScoredModule] = []
    for m in modules:
        mod_tags = set(m["tags"])
        mod_aliases = set(m["aliases"])

        exact = len(mod_tags & flat_tags)
        alias = len(mod_aliases & flat_tags)
        bm25_raw = bm25_scores.get(m["key"], 0.0)
        # normalize bm25 to [0,1]
        bm25_val = bm25_raw / (1.0 + bm25_raw)
        priority = m.get("priority", 0)
        penalty = len(mod_tags & _BROAD_TAGS)

        score = (
            settings.retrieval_alpha * exact
            + settings.retrieval_beta * alias
            + settings.retrieval_gamma * bm25_val
            + settings.retrieval_delta * priority
            - settings.retrieval_epsilon * penalty
        )
        scored.append(
            ScoredModule(
                key=m["key"],
                kind=m["kind"],
                name=m["name"],
                tags=m["tags"],
                aliases=m["aliases"],
                content=m["content"],
                priority=priority,
                score=score,
                reason={
                    "exact": exact,
                    "alias": alias,
                    "bm25": bm25_val,
                    "priority": priority,
                    "penalty": penalty,
                },
            )
        )
    return scored


async def retrieve_modules(
    session: AsyncSession,
    tags: StateTags,
    user_input: str,
    top_k: int | None = None,
) -> tuple[list[ScoredModule], list[dict]]:
    settings = get_settings()
    k = top_k or settings.retrieval_top_k
    modules = await _load_all_modules(session)
    if not modules:
        return [], []
    scored = _score_modules(modules, tags, user_input)
    scored.sort(key=lambda s: s.score, reverse=True)
    top = scored[:k]
    candidates_dump = [
        {
            "key": s.key,
            "kind": s.kind,
            "score": s.score,
            "reason": s.reason,
        }
        for s in scored
    ]
    return top, candidates_dump


def scored_to_prompt_modules(scored: list[ScoredModule]) -> list[dict[str, Any]]:
    return [
        {
            "key": s.key,
            "kind": s.kind,
            "name": s.name,
            "tags": s.tags,
            "content": s.content,
            "priority": s.priority,
        }
        for s in scored
    ]
