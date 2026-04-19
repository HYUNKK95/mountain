"""Retrieval 서비스 — DB 로그와 연계."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import RetrievalLog
from ..retrieval.retriever import ScoredModule, retrieve_modules
from ..retrieval.tag_extractor import StateTags


async def retrieve_and_log(
    session: AsyncSession,
    tags: StateTags,
    user_input: str,
    scene_id: int | None = None,
) -> list[ScoredModule]:
    top, candidates = await retrieve_modules(session, tags, user_input)
    log = RetrievalLog(
        scene_id=scene_id,
        candidates_json=candidates,
        selected_keys_json=[s.key for s in top],
        reasons_json={s.key: s.reason for s in top},
        state_tags_json={
            "event": tags.event_tags,
            "condition": tags.condition_tags,
            "relation": tags.relation_tags,
            "faction": tags.faction_tags,
            "scene": tags.scene_tags,
            "time": tags.time_tags,
            "martial": tags.martial_tags,
        },
    )
    session.add(log)
    await session.flush()
    return top
