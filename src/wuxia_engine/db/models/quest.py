"""ActiveQuest — 진행 중인 퀘스트 (plan.md §3-2)."""

from __future__ import annotations

from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class ActiveQuest(Base):
    __tablename__ = "active_quests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[int] = mapped_column(
        ForeignKey("user_characters.id", ondelete="CASCADE"), index=True
    )
    quest_key: Mapped[str] = mapped_column(String(64), index=True)
    status: Mapped[str] = mapped_column(String(16), default="수락")
    progress_json: Mapped[dict] = mapped_column(JSON, default=dict)
    reward_json: Mapped[dict] = mapped_column(JSON, default=dict)
