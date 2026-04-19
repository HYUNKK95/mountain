"""LearnedArt — 캐릭터가 습득한 무공 (plan.md §3-2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class LearnedArt(Base):
    __tablename__ = "learned_arts"
    __table_args__ = (UniqueConstraint("character_id", "martial_art_id", name="uq_char_art"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[int] = mapped_column(
        ForeignKey("user_characters.id", ondelete="CASCADE"), index=True
    )
    martial_art_id: Mapped[int] = mapped_column(
        ForeignKey("martial_arts.id", ondelete="CASCADE"), index=True
    )
    proficiency: Mapped[int] = mapped_column(Integer, default=0)  # 0~100(%)
    learn_path: Mapped[str] = mapped_column(String(64), default="기연")
    learned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
