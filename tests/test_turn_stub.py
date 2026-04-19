"""E2E 턴 테스트 (stub 모드). plan.md §10 완료 기준."""
from __future__ import annotations

import os

import pytest
from sqlalchemy import select


@pytest.mark.asyncio
async def test_turn_full_pipeline(tmp_path):
    os.environ["DB_URL"] = f"sqlite+aiosqlite:///{tmp_path}/t.db"
    os.environ["LLM_OFFLINE_STUB"] = "1"

    from wuxia_engine.settings import get_settings

    get_settings.cache_clear()  # type: ignore[attr-defined]
    import wuxia_engine.db.session as dbs
    dbs._engine = None
    dbs._sessionmaker = None

    from wuxia_engine.llm.router import get_llm_client

    get_llm_client.cache_clear()  # type: ignore[attr-defined]

    from wuxia_engine.db import models  # noqa: F401
    from wuxia_engine.db.base import Base
    from wuxia_engine.db.session import get_engine, session_scope
    from wuxia_engine.seed.loader import seed_all
    from wuxia_engine.services.character_service import create_character
    from wuxia_engine.services.session_service import create_session
    from wuxia_engine.services.turn_orchestrator import run_turn

    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_all()

    async with session_scope() as s:
        story = await create_session(s, "시나리오1")
        build = await create_character(
            s,
            session_id=story.id,
            name="무명",
            gender="남",
            age=22,
            background_key="강호_유랑낭인",
        )
        assert build.orm.id

    # 턴 1회
    async with session_scope() as s:
        from wuxia_engine.db.models import StorySession

        story = (
            await s.execute(select(StorySession))
        ).scalars().first()
        result = await run_turn(s, story, "객잔 이층으로 올라가 낭인을 살핀다")
        assert result.narration
        assert "◈ 기본 정보" in result.status_box_text
        assert result.scene.id > 0
