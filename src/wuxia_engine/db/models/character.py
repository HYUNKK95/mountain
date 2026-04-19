"""UserCharacter (플레이어 캐릭터) 모델 (plan.md §3-2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class UserCharacter(Base):
    __tablename__ = "user_characters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("story_sessions.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(64))
    gender: Mapped[str] = mapped_column(String(16))
    age: Mapped[int] = mapped_column(Integer)
    background_key: Mapped[str] = mapped_column(String(64))
    background_detail: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    constitution: Mapped[str] = mapped_column(String(32), default="공명지체")
    faction_id: Mapped[int | None] = mapped_column(
        ForeignKey("factions.id", ondelete="SET NULL"), nullable=True
    )

    tier: Mapped[str] = mapped_column(String(16), default="범인")
    tier_progress: Mapped[int] = mapped_column(Integer, default=0)

    # 성장 스탯 1~1000 (MASTER_PROMPT §3-3)
    stat_geungol: Mapped[int] = mapped_column(Integer, default=10)   # 근골
    stat_oseong: Mapped[int] = mapped_column(Integer, default=10)     # 오성
    stat_sinbeop: Mapped[int] = mapped_column(Integer, default=10)    # 신법
    stat_cheryeok: Mapped[int] = mapped_column(Integer, default=10)   # 체력(성장)
    stat_naegong: Mapped[int] = mapped_column(Integer, default=1)     # 내공(성장)
    stat_maeryeok: Mapped[int] = mapped_column(Integer, default=10)   # 매력
    stat_giyeon: Mapped[int] = mapped_column(Integer, default=10)     # 기연

    # 현재 자원 — 성장 스탯과 컬럼 완전 분리(plan.md T2)
    hp_current: Mapped[int] = mapped_column(Integer, default=100)
    hp_max: Mapped[int] = mapped_column(Integer, default=100)
    ki_current: Mapped[int] = mapped_column(Integer, default=10)
    ki_max: Mapped[int] = mapped_column(Integer, default=10)
    mp_current: Mapped[int] = mapped_column(Integer, default=100)
    mp_max: Mapped[int] = mapped_column(Integer, default=100)
    fatigue: Mapped[int] = mapped_column(Integer, default=0)

    reputation: Mapped[int] = mapped_column(Integer, default=0)
    money_mun: Mapped[int] = mapped_column(Integer, default=100)

    current_location: Mapped[str] = mapped_column(String(128), default="중원 외곽")
    current_scene_tag: Mapped[str | None] = mapped_column(String(128), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
