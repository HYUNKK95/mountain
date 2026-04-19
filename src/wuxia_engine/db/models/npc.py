"""NPC 모델 (plan.md §3-2, MASTER_PROMPT §8-1)."""

from __future__ import annotations

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class NPC(Base):
    __tablename__ = "npcs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64))
    faction_id: Mapped[int | None] = mapped_column(
        ForeignKey("factions.id", ondelete="SET NULL"), nullable=True
    )
    position: Mapped[str | None] = mapped_column(String(64), nullable=True)
    tier: Mapped[str] = mapped_column(String(16), default="일류")
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    appearance_json: Mapped[dict] = mapped_column(JSON, default=dict)
    personality_json: Mapped[list] = mapped_column(JSON, default=list)
    speech_style: Mapped[str | None] = mapped_column(String(255), nullable=True)
    speech_examples_json: Mapped[list] = mapped_column(JSON, default=list)
    martial_arts_json: Mapped[dict] = mapped_column(JSON, default=dict)
    combat_style: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hidden_info: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    goals_json: Mapped[list] = mapped_column(JSON, default=list)
    relation_baseline: Mapped[int] = mapped_column(Integer, default=0)
    first_scene_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    locked: Mapped[bool] = mapped_column(Boolean, default=True)
    alive: Mapped[bool] = mapped_column(Boolean, default=True)
    last_known_location: Mapped[str | None] = mapped_column(String(128), nullable=True)
    last_updated_scene: Mapped[int | None] = mapped_column(Integer, nullable=True)
