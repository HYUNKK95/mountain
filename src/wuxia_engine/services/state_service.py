"""상태 요약 & 상태 업데이트 적용 (plan.md §5-5)."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import (
    NPC,
    FactionReputation,
    Relationship,
    StateChangeLog,
    StatusEffectInstance,
    StorySession,
    UserCharacter,
)


def _clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, v))


async def build_state_summary(
    session: AsyncSession, story: StorySession, character: UserCharacter
) -> dict[str, Any]:
    rels = (
        await session.execute(
            select(Relationship).where(Relationship.character_id == character.id)
        )
    ).scalars().all()
    status_effects = (
        await session.execute(
            select(StatusEffectInstance).where(
                StatusEffectInstance.character_id == character.id,
                StatusEffectInstance.active == True,  # noqa: E712
            )
        )
    ).scalars().all()
    return {
        "session_id": story.id,
        "turn": story.current_turn,
        "day": story.current_day,
        "season": story.current_season,
        "weather": story.current_weather,
        "tier": character.tier,
        "constitution": character.constitution,
        "location": character.current_location,
        "resources": {
            "hp": [character.hp_current, character.hp_max],
            "ki": [character.ki_current, character.ki_max],
            "mp": [character.mp_current, character.mp_max],
            "fatigue": character.fatigue,
        },
        "stats": {
            "geungol": character.stat_geungol,
            "oseong": character.stat_oseong,
            "sinbeop": character.stat_sinbeop,
            "cheryeok": character.stat_cheryeok,
            "naegong": character.stat_naegong,
            "maeryeok": character.stat_maeryeok,
            "giyeon": character.stat_giyeon,
        },
        "reputation": character.reputation,
        "money_mun": character.money_mun,
        "relations_count": len(rels),
        "status_effects": [
            {"key": s.effect_key, "stage": s.stage} for s in status_effects
        ],
    }


async def apply_state_update(
    session: AsyncSession,
    story: StorySession,
    character: UserCharacter,
    state_update: dict,
    scene_id: int,
) -> dict:
    """state updater 출력 JSON을 DB에 반영. 변경 diff를 반환."""
    diff: dict[str, Any] = {}
    res = state_update.get("resources") or {}
    for key, col, lo, hi in (
        ("hp", "hp_current", 0, character.hp_max),
        ("ki", "ki_current", 0, character.ki_max),
        ("mp", "mp_current", 0, character.mp_max),
    ):
        delta = int(res.get(key, 0) or 0)
        if delta:
            old = getattr(character, col)
            new = _clamp(old + delta, lo, hi)
            setattr(character, col, new)
            diff.setdefault("resources", {})[key] = [old, new]
            session.add(
                StateChangeLog(
                    scene_id=scene_id,
                    character_id=character.id,
                    field_path=col,
                    old_value=str(old),
                    new_value=str(new),
                    reason=f"state_updater {key}_delta={delta}",
                )
            )

    fatigue_delta = int(res.get("fatigue", 0) or 0)
    if fatigue_delta:
        old = character.fatigue
        character.fatigue = _clamp(old + fatigue_delta, 0, 100)
        diff.setdefault("resources", {})["fatigue"] = [old, character.fatigue]

    # 관계 변경
    for r in state_update.get("relations") or []:
        key_or_id = r.get("npc_id") or r.get("npc_key")
        delta = int(r.get("delta", 0) or 0)
        if not key_or_id or not delta:
            continue
        npc = None
        if isinstance(key_or_id, int):
            npc = (
                await session.execute(select(NPC).where(NPC.id == key_or_id))
            ).scalar_one_or_none()
        if npc is None:
            npc = (
                await session.execute(
                    select(NPC).where(NPC.key == str(key_or_id))
                )
            ).scalar_one_or_none()
        if npc is None:
            continue
        rel = (
            await session.execute(
                select(Relationship).where(
                    Relationship.character_id == character.id,
                    Relationship.npc_id == npc.id,
                )
            )
        ).scalar_one_or_none()
        if rel is None:
            rel = Relationship(character_id=character.id, npc_id=npc.id)
            session.add(rel)
        old = rel.relation_value
        rel.relation_value = _clamp(old + delta, -100, 100)
        if r.get("new_label"):
            rel.emotion_label = r["new_label"]
        diff.setdefault("relations", []).append(
            {"npc": npc.key, "from": old, "to": rel.relation_value}
        )

    # 명성
    rep = state_update.get("reputation") or {}
    rdelta = int(rep.get("delta", 0) or 0)
    if rdelta:
        old = character.reputation
        character.reputation = _clamp(old + rdelta, -100, 100)
        diff["reputation"] = [old, character.reputation]
    for fd in rep.get("faction_deltas") or []:
        fkey = fd.get("faction") or fd.get("key")
        fdelta = int(fd.get("delta", 0) or 0)
        if not fkey or not fdelta:
            continue
        from ..db.models import Faction  # lazy import to avoid cycle

        faction = (
            await session.execute(select(Faction).where(Faction.key == fkey))
        ).scalar_one_or_none()
        if faction is None:
            continue
        frep = (
            await session.execute(
                select(FactionReputation).where(
                    FactionReputation.character_id == character.id,
                    FactionReputation.faction_id == faction.id,
                )
            )
        ).scalar_one_or_none()
        if frep is None:
            frep = FactionReputation(character_id=character.id, faction_id=faction.id)
            session.add(frep)
        old = frep.value
        frep.value = _clamp(old + fdelta, -100, 100)
        diff.setdefault("faction_reputations", []).append(
            {"faction": fkey, "from": old, "to": frep.value}
        )

    # 상태이상
    for eff in state_update.get("status_effects") or []:
        key = eff.get("key")
        action = eff.get("action", "apply")
        stage = int(eff.get("stage", 1) or 1)
        if not key:
            continue
        existing = (
            await session.execute(
                select(StatusEffectInstance).where(
                    StatusEffectInstance.character_id == character.id,
                    StatusEffectInstance.effect_key == key,
                    StatusEffectInstance.active == True,  # noqa: E712
                )
            )
        ).scalar_one_or_none()
        if action in ("apply", "worsen"):
            if existing is None:
                inst = StatusEffectInstance(
                    character_id=character.id,
                    effect_key=key,
                    stage=stage,
                    max_stage=max(3, stage),
                    applied_scene_id=scene_id,
                )
                session.add(inst)
            else:
                existing.stage = _clamp(max(existing.stage, stage), 1, existing.max_stage)
            diff.setdefault("status_effects", []).append(
                {"key": key, "action": action, "stage": stage}
            )
        elif action == "cure" and existing is not None:
            existing.active = False
            diff.setdefault("status_effects", []).append({"key": key, "action": "cure"})

    # 위치/시간
    if state_update.get("location"):
        old = character.current_location
        character.current_location = str(state_update["location"])[:128]
        diff["location"] = [old, character.current_location]
    time_adv = int(state_update.get("time_advance_minutes", 0) or 0)
    if time_adv:
        diff["time_advance_minutes"] = time_adv

    return diff
