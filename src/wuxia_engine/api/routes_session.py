"""Session API (plan.md §4-2)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..services.session_service import (
    create_session,
    get_session_by_id,
    list_sessions,
    session_to_dto,
)
from .deps import get_session

router = APIRouter(prefix="/sessions", tags=["session"])


class SessionCreateReq(BaseModel):
    title: str | None = None


@router.get("")
async def list_sessions_api(db: AsyncSession = Depends(get_session)) -> list[dict]:
    return [session_to_dto(s) for s in await list_sessions(db)]


@router.post("", status_code=201)
async def create_session_api(
    body: SessionCreateReq, db: AsyncSession = Depends(get_session)
) -> dict:
    s = await create_session(db, body.title)
    return session_to_dto(s)


@router.get("/{session_id}")
async def get_session_api(
    session_id: int, db: AsyncSession = Depends(get_session)
) -> dict:
    s = await get_session_by_id(db, session_id)
    if s is None:
        raise HTTPException(404, "session not found")
    return session_to_dto(s)
