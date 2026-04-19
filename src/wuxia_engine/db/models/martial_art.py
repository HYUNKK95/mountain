"""MartialArt 마스터 데이터 (plan.md §3-2, MASTER_PROMPT §4-1)."""

from __future__ import annotations

from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class MartialArt(Base):
    __tablename__ = "martial_arts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64))
    category: Mapped[str] = mapped_column(String(32))  # 심법/검법/권법/장법/도법/...
    grade: Mapped[str] = mapped_column(String(16), default="하품")  # 하/중/상/극/신
    faction_id: Mapped[int | None] = mapped_column(
        ForeignKey("factions.id", ondelete="SET NULL"), nullable=True
    )
    attribute: Mapped[str | None] = mapped_column(String(32), nullable=True)
    max_proficiency: Mapped[int] = mapped_column(Integer, default=100)
    ki_cost: Mapped[int] = mapped_column(Integer, default=0)
    ki_regen: Mapped[int] = mapped_column(Integer, default=0)
    effects_json: Mapped[dict] = mapped_column(JSON, default=dict)
    mastery_bonuses_json: Mapped[dict] = mapped_column(JSON, default=dict)
    requirements_json: Mapped[dict] = mapped_column(JSON, default=dict)
