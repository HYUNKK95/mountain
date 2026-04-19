"""StorySession — 세션 메타 (plan.md §3-2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class StorySession(Base):
    __tablename__ = "story_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(128), default="새 세션")
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    current_turn: Mapped[int] = mapped_column(Integer, default=0)
    current_day: Mapped[int] = mapped_column(Integer, default=1)
    current_season: Mapped[str] = mapped_column(String(8), default="봄")
    current_weather: Mapped[str] = mapped_column(String(16), default="맑음")
    rng_seed: Mapped[int] = mapped_column(BigInteger, default=0)
    llm_provider: Mapped[str] = mapped_column(String(16), default="google")
    planner_model: Mapped[str] = mapped_column(String(64), default="gemini-2.5-pro")
    writer_model: Mapped[str] = mapped_column(String(64), default="gemini-2.5-pro")
    state_model: Mapped[str] = mapped_column(String(64), default="gemini-2.0-flash")
    summary_model: Mapped[str] = mapped_column(String(64), default="gemini-2.0-flash")
    meta_json: Mapped[dict] = mapped_column(JSON, default=dict)
