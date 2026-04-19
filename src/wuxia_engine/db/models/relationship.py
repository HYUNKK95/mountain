"""Relationship — 플레이어-NPC 관계 (plan.md §3-2)."""

from __future__ import annotations

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class Relationship(Base):
    __tablename__ = "relationships"
    __table_args__ = (UniqueConstraint("character_id", "npc_id", name="uq_char_npc"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[int] = mapped_column(
        ForeignKey("user_characters.id", ondelete="CASCADE"), index=True
    )
    npc_id: Mapped[int] = mapped_column(
        ForeignKey("npcs.id", ondelete="CASCADE"), index=True
    )
    relation_value: Mapped[int] = mapped_column(Integer, default=0)  # -100~+100
    emotion_label: Mapped[str] = mapped_column(String(16), default="중립")
    relation_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    trust_depth: Mapped[str | None] = mapped_column(String(32), nullable=True)
    shared_secrets_json: Mapped[list] = mapped_column(JSON, default=list)
    shared_events_json: Mapped[list] = mapped_column(JSON, default=list)
    hidden_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    debt_to_player_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    player_debt_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    last_known_location: Mapped[str | None] = mapped_column(String(128), nullable=True)
    last_updated_scene_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
