"""Character API (plan.md §4-3)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import UserCharacter
from ..schemas.character import CharacterCreateRequest
from ..services.character_service import character_to_dto, create_character
from .deps import get_session

router = APIRouter(prefix="/characters", tags=["character"])


@router.post("", status_code=201)
async def create_character_api(
    body: CharacterCreateRequest, db: AsyncSession = Depends(get_session)
) -> dict:
    build = await create_character(
        db,
        session_id=body.session_id,
        name=body.name,
        gender=body.gender,
        age=body.age,
        background_key=body.background_key,
        extra=body.extra,
    )
    return character_to_dto(build.orm, build.notes)


@router.get("/{character_id}")
async def get_character_api(
    character_id: int, db: AsyncSession = Depends(get_session)
) -> dict:
    ch = (
        await db.execute(select(UserCharacter).where(UserCharacter.id == character_id))
    ).scalar_one_or_none()
    if ch is None:
        raise HTTPException(404, "character not found")
    return character_to_dto(ch)


@router.get("/by-session/{session_id}")
async def get_character_by_session(
    session_id: int, db: AsyncSession = Depends(get_session)
) -> dict:
    ch = (
        await db.execute(
            select(UserCharacter).where(UserCharacter.session_id == session_id)
        )
    ).scalar_one_or_none()
    if ch is None:
        raise HTTPException(404, "character not found")
    return character_to_dto(ch)
