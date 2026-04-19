import pytest

from wuxia_engine.services.character_service import BACKGROUND_DEFAULTS, create_character


def test_backgrounds_cover_13():
    assert len(BACKGROUND_DEFAULTS) == 14  # 구대3 + 오대3 + 강호3 + 사도2 + 특수3 = 14(플랜의 13+폐공후예 1 추가)
    # plan.md는 13~14 범위. 최소 13개 이상 존재 보장.
    assert len(BACKGROUND_DEFAULTS) >= 13


@pytest.mark.asyncio
async def test_create_character_auto_correction(tmp_path, monkeypatch):
    # 간단한 in-memory DB 사용을 위해 설정 오버라이드
    import os

    os.environ["DB_URL"] = f"sqlite+aiosqlite:///{tmp_path}/t.db"
    from wuxia_engine.settings import get_settings

    get_settings.cache_clear()  # type: ignore[attr-defined]

    from sqlalchemy.ext.asyncio import create_async_engine

    import wuxia_engine.db.session as dbs
    from wuxia_engine.db import models  # noqa: F401
    from wuxia_engine.db.base import Base
    from wuxia_engine.db.session import session_scope

    # 엔진 재생성
    dbs._engine = None
    dbs._sessionmaker = None
    eng = create_async_engine(os.environ["DB_URL"])
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_scope() as s:
        from wuxia_engine.services.session_service import create_session

        story = await create_session(s, "테스트")
        build = await create_character(
            s,
            session_id=story.id,
            name="무명",
            gender="남",
            age=22,
            background_key="없는키",
        )
        assert "유랑낭인" in build.orm.background_key
        assert build.orm.hp_current == build.orm.hp_max
        assert build.notes  # 자동 보정 알림 존재
