"""Admin API (plan.md §4-7)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import NPC, ConstitutionRule, DictionaryModule, RuleModule
from ..schemas.admin import (
    ConstitutionDTO,
    DictModuleDTO,
    LLMConfigDTO,
    RuleModuleDTO,
)
from ..settings import get_settings
from .deps import get_session, require_admin

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


# --- Constitution ---
@router.get("/constitutions")
async def list_constitutions(db: AsyncSession = Depends(get_session)):
    rows = (await db.execute(select(ConstitutionRule))).scalars().all()
    return [
        {"id": r.id, "version": r.version, "active": r.active, "content": r.content[:200]}
        for r in rows
    ]


@router.put("/constitutions/{cid}")
async def update_constitution(
    cid: int, body: ConstitutionDTO, db: AsyncSession = Depends(get_session)
):
    row = (
        await db.execute(select(ConstitutionRule).where(ConstitutionRule.id == cid))
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "not found")
    row.version = body.version
    row.content = body.content
    row.active = body.active
    return {"ok": True}


# --- Rule ---
@router.get("/rules")
async def list_rules(db: AsyncSession = Depends(get_session)):
    rows = (await db.execute(select(RuleModule))).scalars().all()
    return [
        {
            "id": r.id,
            "key": r.key,
            "name": r.name,
            "tags": r.tags_json,
            "priority": r.priority,
            "active": r.active,
        }
        for r in rows
    ]


@router.post("/rules", status_code=201)
async def create_rule(body: RuleModuleDTO, db: AsyncSession = Depends(get_session)):
    row = RuleModule(
        key=body.key,
        name=body.name,
        tags_json=body.tags,
        aliases_json=body.aliases,
        content=body.content,
        priority=body.priority,
        active=body.active,
    )
    db.add(row)
    await db.flush()
    return {"id": row.id}


@router.put("/rules/{rid}")
async def update_rule(
    rid: int, body: RuleModuleDTO, db: AsyncSession = Depends(get_session)
):
    row = (await db.execute(select(RuleModule).where(RuleModule.id == rid))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "not found")
    row.key = body.key
    row.name = body.name
    row.tags_json = body.tags
    row.aliases_json = body.aliases
    row.content = body.content
    row.priority = body.priority
    row.active = body.active
    return {"ok": True}


# --- Dict ---
@router.get("/dicts")
async def list_dicts(db: AsyncSession = Depends(get_session)):
    rows = (await db.execute(select(DictionaryModule))).scalars().all()
    return [
        {"id": r.id, "key": r.key, "name": r.name, "tags": r.tags_json, "active": r.active}
        for r in rows
    ]


@router.post("/dicts", status_code=201)
async def create_dict(body: DictModuleDTO, db: AsyncSession = Depends(get_session)):
    row = DictionaryModule(
        key=body.key,
        name=body.name,
        tags_json=body.tags,
        aliases_json=body.aliases,
        content=body.content,
        active=body.active,
    )
    db.add(row)
    await db.flush()
    return {"id": row.id}


# --- NPC ---
@router.get("/npcs")
async def list_npcs(db: AsyncSession = Depends(get_session)):
    rows = (await db.execute(select(NPC))).scalars().all()
    return [
        {"id": n.id, "key": n.key, "name": n.name, "tier": n.tier, "locked": n.locked}
        for n in rows
    ]


# --- LLM config ---
@router.get("/llm-config", response_model=LLMConfigDTO)
async def get_llm_config() -> LLMConfigDTO:
    s = get_settings()
    return LLMConfigDTO(
        provider=s.llm_provider,
        planner_model=s.llm_model_planner,
        writer_model=s.llm_model_writer,
        state_model=s.llm_model_state,
        summary_model=s.llm_model_summary,
    )
