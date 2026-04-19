"""Scene — 한 턴 기록 (plan.md §3-2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class Scene(Base):
    __tablename__ = "scenes"
    __table_args__ = (UniqueConstraint("session_id", "turn_index", name="uq_session_turn"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("story_sessions.id", ondelete="CASCADE"), index=True
    )
    turn_index: Mapped[int] = mapped_column(Integer, index=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    user_input: Mapped[str] = mapped_column(Text)
    planner_json: Mapped[dict] = mapped_column(JSON, default=dict)
    writer_raw: Mapped[str] = mapped_column(Text, default="")
    narration: Mapped[str] = mapped_column(Text, default="")
    status_box_text: Mapped[str] = mapped_column(Text, default="")
    state_diff_json: Mapped[dict] = mapped_column(JSON, default=dict)
    tags_json: Mapped[dict] = mapped_column(JSON, default=dict)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    cost_tokens_json: Mapped[dict] = mapped_column(JSON, default=dict)
    location_snapshot: Mapped[str | None] = mapped_column(String(128), nullable=True)
    character_snapshot_json: Mapped[dict] = mapped_column(JSON, default=dict)
