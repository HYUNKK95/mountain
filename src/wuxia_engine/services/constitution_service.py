"""Constitution(헌법) 조회 서비스 (plan.md §5-2)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import ConstitutionRule


async def get_active_constitution(session: AsyncSession) -> str:
    row = (
        await session.execute(
            select(ConstitutionRule).where(ConstitutionRule.active == True).order_by(ConstitutionRule.id.desc())  # noqa: E712
        )
    ).scalar_one_or_none()
    if row is None:
        return "(Constitution 미설정)"
    return row.content
