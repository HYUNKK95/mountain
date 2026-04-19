"""BreakthroughAttempt — 경지 돌파 시도 (plan.md §3-2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class BreakthroughAttempt(Base):
    __tablename__ = "breakthrough_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[int] = mapped_column(
        ForeignKey("user_characters.id", ondelete="CASCADE"), index=True
    )
    from_tier: Mapped[str] = mapped_column(String(16))
    to_tier: Mapped[str] = mapped_column(String(16))
    result: Mapped[str] = mapped_column(String(16))  # 성공/실패/주화입마/내상/폐공
    context_json: Mapped[dict] = mapped_column(JSON, default=dict)
    scene_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
