"""StatusEffectInstance — 캐릭터에 적용된 상태이상 (plan.md §3-2)."""

from __future__ import annotations

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class StatusEffectInstance(Base):
    __tablename__ = "status_effects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[int] = mapped_column(
        ForeignKey("user_characters.id", ondelete="CASCADE"), index=True
    )
    effect_key: Mapped[str] = mapped_column(String(64), index=True)
    stage: Mapped[int] = mapped_column(Integer, default=1)
    max_stage: Mapped[int] = mapped_column(Integer, default=1)
    per_turn_effect_json: Mapped[dict] = mapped_column(JSON, default=dict)
    stat_penalty_json: Mapped[dict] = mapped_column(JSON, default=dict)
    worsen_trigger_json: Mapped[list] = mapped_column(JSON, default=list)
    cure_condition_json: Mapped[list] = mapped_column(JSON, default=list)
    applied_scene_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
