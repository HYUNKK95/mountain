"""Info API (plan.md §4-6)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import (
    NPC,
    CauseEffect,
    Faction,
    FactionReputation,
    InventoryItem,
    LearnedArt,
    MartialArt,
    Relationship,
    StatusEffectInstance,
    UserCharacter,
)
from .deps import get_session

router = APIRouter(prefix="/info", tags=["info"])


async def _char(db: AsyncSession, character_id: int) -> UserCharacter:
    ch = (
        await db.execute(select(UserCharacter).where(UserCharacter.id == character_id))
    ).scalar_one_or_none()
    if ch is None:
        raise HTTPException(404, "character not found")
    return ch


@router.get("/{character_id}/npcs")
async def list_npcs(character_id: int, db: AsyncSession = Depends(get_session)):
    await _char(db, character_id)
    rows = (
        await db.execute(
            select(Relationship, NPC).join(NPC, NPC.id == Relationship.npc_id).where(
                Relationship.character_id == character_id
            )
        )
    ).all()
    return [
        {
            "npc_id": n.id,
            "key": n.key,
            "name": n.name,
            "tier": n.tier,
            "relation_value": r.relation_value,
            "emotion_label": r.emotion_label,
        }
        for r, n in rows
    ]


@router.get("/{character_id}/causes")
async def list_causes(character_id: int, db: AsyncSession = Depends(get_session)):
    await _char(db, character_id)
    rows = (
        await db.execute(
            select(CauseEffect).where(CauseEffect.character_id == character_id)
        )
    ).scalars().all()
    return [
        {"id": c.id, "type": c.type, "description": c.description, "used": c.used}
        for c in rows
    ]


@router.get("/{character_id}/reputation")
async def get_reputation(character_id: int, db: AsyncSession = Depends(get_session)):
    ch = await _char(db, character_id)
    rows = (
        await db.execute(
            select(FactionReputation, Faction).join(
                Faction, Faction.id == FactionReputation.faction_id
            ).where(FactionReputation.character_id == character_id)
        )
    ).all()
    return {
        "reputation": ch.reputation,
        "factions": [
            {"key": f.key, "name": f.name, "value": fr.value} for fr, f in rows
        ],
    }


@router.get("/{character_id}/martials")
async def list_martials(character_id: int, db: AsyncSession = Depends(get_session)):
    await _char(db, character_id)
    rows = (
        await db.execute(
            select(LearnedArt, MartialArt)
            .join(MartialArt, MartialArt.id == LearnedArt.martial_art_id)
            .where(LearnedArt.character_id == character_id)
        )
    ).all()
    return [
        {"key": m.key, "name": m.name, "grade": m.grade, "proficiency": la.proficiency}
        for la, m in rows
    ]


@router.get("/{character_id}/inventory")
async def get_inventory(character_id: int, db: AsyncSession = Depends(get_session)):
    ch = await _char(db, character_id)
    rows = (
        await db.execute(
            select(InventoryItem).where(InventoryItem.character_id == character_id)
        )
    ).scalars().all()
    return {
        "money_mun": ch.money_mun,
        "items": [{"key": i.item_key, "qty": i.qty, "meta": i.meta_json} for i in rows],
    }


@router.get("/{character_id}/status-effects")
async def list_status_effects(character_id: int, db: AsyncSession = Depends(get_session)):
    await _char(db, character_id)
    rows = (
        await db.execute(
            select(StatusEffectInstance).where(
                StatusEffectInstance.character_id == character_id
            )
        )
    ).scalars().all()
    return [
        {"key": s.effect_key, "stage": s.stage, "max_stage": s.max_stage, "active": s.active}
        for s in rows
    ]
