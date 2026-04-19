"""Session 서비스 (plan.md §4-2)."""

from __future__ import annotations

import time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import StorySession
from ..settings import get_settings


async def create_session(session: AsyncSession, title: str | None = None) -> StorySession:
    settings = get_settings()
    story = StorySession(
        title=title or "새 세션",
        active=True,
        rng_seed=int(time.time()),
        llm_provider=settings.llm_provider,
        planner_model=settings.llm_model_planner,
        writer_model=settings.llm_model_writer,
        state_model=settings.llm_model_state,
        summary_model=settings.llm_model_summary,
    )
    session.add(story)
    await session.flush()
    return story


async def get_session_by_id(session: AsyncSession, session_id: int) -> StorySession | None:
    return (
        await session.execute(
            select(StorySession).where(StorySession.id == session_id)
        )
    ).scalar_one_or_none()


async def list_sessions(session: AsyncSession) -> list[StorySession]:
    return list(
        (await session.execute(select(StorySession).order_by(StorySession.id.desc()))).scalars().all()
    )


def session_to_dto(s: StorySession) -> dict:
    return {
        "id": s.id,
        "title": s.title,
        "active": s.active,
        "started_at": s.started_at.isoformat() if s.started_at else "",
        "current_turn": s.current_turn,
        "current_day": s.current_day,
        "current_season": s.current_season,
        "current_weather": s.current_weather,
        "llm_provider": s.llm_provider,
        "planner_model": s.planner_model,
        "writer_model": s.writer_model,
    }
