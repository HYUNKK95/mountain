"""CauseEffect — 인과(은·원·업·연·채) (plan.md §3-2, MASTER_PROMPT §9-1)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class CauseEffect(Base):
    __tablename__ = "cause_effects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[int] = mapped_column(
        ForeignKey("user_characters.id", ondelete="CASCADE"), index=True
    )
    type: Mapped[str] = mapped_column(String(8))  # 은/원/업/연/채
    description: Mapped[str] = mapped_column(String(512))
    involved_npc_id: Mapped[int | None] = mapped_column(
        ForeignKey("npcs.id", ondelete="SET NULL"), nullable=True
    )
    faction_id: Mapped[int | None] = mapped_column(
        ForeignKey("factions.id", ondelete="SET NULL"), nullable=True
    )
    potential_event: Mapped[str | None] = mapped_column(String(512), nullable=True)
    trigger_condition_json: Mapped[dict] = mapped_column(JSON, default=dict)
    trigger_priority: Mapped[int] = mapped_column(Integer, default=0)
    expiry: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_scene_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
