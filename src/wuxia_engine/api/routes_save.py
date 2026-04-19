"""Save/Load API (plan.md §4-5)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..services.save_service import (
    list_saves,
    load_snapshot,
    rollback_to_turn,
    save_snapshot,
)
from .deps import get_session

router = APIRouter(prefix="/saves", tags=["save"])


class SaveReq(BaseModel):
    session_id: int
    name: str | None = None


class LoadReq(BaseModel):
    save_id: str
    slot_type: str  # auto|manual


class RollbackReq(BaseModel):
    session_id: int
    turn_index: int


@router.get("")
async def list_saves_api() -> dict:
    return list_saves()


@router.post("/manual", status_code=201)
async def save_manual(body: SaveReq, db: AsyncSession = Depends(get_session)) -> dict:
    return await save_snapshot(db, body.session_id, auto=False, name=body.name)


@router.post("/load")
async def load(body: LoadReq, db: AsyncSession = Depends(get_session)) -> dict:
    try:
        session_id = await load_snapshot(db, body.save_id, body.slot_type)
    except FileNotFoundError:
        raise HTTPException(404, "save not found")
    return {"session_id": session_id}


@router.post("/rollback")
async def rollback(body: RollbackReq, db: AsyncSession = Depends(get_session)) -> dict:
    turn = await rollback_to_turn(db, body.session_id, body.turn_index)
    return {"session_id": body.session_id, "rolled_back_to": turn}
