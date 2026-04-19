"""Faction (세력) 모델 (plan.md §3-2, MASTER_PROMPT §2-2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class Faction(Base):
    __tablename__ = "factions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64))
    classification: Mapped[str] = mapped_column(String(32))
    symbolic_arts: Mapped[str | None] = mapped_column(String(255), nullable=True)
    traits: Mapped[str | None] = mapped_column(String(255), nullable=True)
    initial_relations_json: Mapped[dict] = mapped_column(JSON, default=dict)
    alive_status: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
