"""Save/Load 서비스 — JSON 스냅샷 (plan.md §4-5)."""

from __future__ import annotations

import json
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import (
    CauseEffect,
    FactionReputation,
    InventoryItem,
    LearnedArt,
    Relationship,
    Scene,
    StatusEffectInstance,
    StorySession,
    UserCharacter,
)
from ..settings import get_settings

AUTO_SLOT_MAX = 3


def _data_dir(auto: bool) -> Path:
    settings = get_settings()
    sub = "auto" if auto else "manual"
    path = settings.data_dir / "saves" / sub
    path.mkdir(parents=True, exist_ok=True)
    return path


async def _dump_session(session: AsyncSession, session_id: int) -> dict:
    story = (
        await session.execute(
            select(StorySession).where(StorySession.id == session_id)
        )
    ).scalar_one_or_none()
    if story is None:
        raise ValueError(f"session {session_id} 없음")

    async def _rows(model, **filters):
        stmt = select(model)
        for k, v in filters.items():
            stmt = stmt.where(getattr(model, k) == v)
        return (await session.execute(stmt)).scalars().all()

    chars = await _rows(UserCharacter, session_id=session_id)
    char_ids = [c.id for c in chars]
    scenes = await _rows(Scene, session_id=session_id)
    relations: list[Any] = []
    inventory: list[Any] = []
    causes: list[Any] = []
    learned: list[Any] = []
    status: list[Any] = []
    frep: list[Any] = []
    for cid in char_ids:
        relations += list(await _rows(Relationship, character_id=cid))
        inventory += list(await _rows(InventoryItem, character_id=cid))
        causes += list(await _rows(CauseEffect, character_id=cid))
        learned += list(await _rows(LearnedArt, character_id=cid))
        status += list(await _rows(StatusEffectInstance, character_id=cid))
        frep += list(await _rows(FactionReputation, character_id=cid))

    def _dict(row: Any) -> dict:
        return {c.name: getattr(row, c.name) for c in row.__table__.columns}

    def _dict_all(rows: list[Any]) -> list[dict]:
        out = []
        for r in rows:
            d = _dict(r)
            # serialize datetimes
            for k, v in list(d.items()):
                if isinstance(v, datetime):
                    d[k] = v.isoformat()
            out.append(d)
        return out

    return {
        "version": "1",
        "saved_at": datetime.utcnow().isoformat(),
        "story_session": _dict_all([story])[0],
        "characters": _dict_all(chars),
        "scenes": _dict_all(scenes),
        "relationships": _dict_all(relations),
        "inventory": _dict_all(inventory),
        "causes": _dict_all(causes),
        "learned_arts": _dict_all(learned),
        "status_effects": _dict_all(status),
        "faction_reputations": _dict_all(frep),
    }


async def save_snapshot(
    session: AsyncSession, session_id: int, auto: bool, name: str | None = None
) -> dict:
    payload = await _dump_session(session, session_id)
    path = _data_dir(auto)
    save_id = f"{int(time.time())}-{uuid.uuid4().hex[:6]}"
    file_name = f"{save_id}.json"
    (path / file_name).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    meta = {
        "save_id": save_id,
        "slot_type": "auto" if auto else "manual",
        "session_id": session_id,
        "turn_index": payload["story_session"]["current_turn"],
        "created_at": payload["saved_at"],
        "name": name,
    }
    (path / f"{save_id}.meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    if auto:
        _rotate_auto_slots(path)
    return meta


def _rotate_auto_slots(path: Path) -> None:
    metas = sorted(path.glob("*.meta.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for m in metas[AUTO_SLOT_MAX:]:
        save_id = m.stem.replace(".meta", "")
        m.unlink(missing_ok=True)
        (path / f"{save_id}.json").unlink(missing_ok=True)


def list_saves() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {"auto": [], "manual": []}
    for kind in ("auto", "manual"):
        path = _data_dir(kind == "auto")
        for m in sorted(path.glob("*.meta.json")):
            out[kind].append(json.loads(m.read_text(encoding="utf-8")))
    return out


async def load_snapshot(session: AsyncSession, save_id: str, slot_type: str) -> int:
    path = _data_dir(slot_type == "auto")
    payload_path = path / f"{save_id}.json"
    if not payload_path.exists():
        raise FileNotFoundError(save_id)
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    # 세션 지우고 복원(MVP 단순화: 같은 session_id로 overwrite)
    session_id = int(payload["story_session"]["id"])
    await session.execute(delete(Scene).where(Scene.session_id == session_id))
    await session.execute(
        delete(UserCharacter).where(UserCharacter.session_id == session_id)
    )
    await session.execute(
        delete(StorySession).where(StorySession.id == session_id)
    )

    def _from(d: dict) -> dict:
        out = {}
        for k, v in d.items():
            if isinstance(v, str) and len(v) > 10 and "T" in v and v.endswith(("Z", "00")) is False:
                try:
                    dt = datetime.fromisoformat(v)
                    out[k] = dt
                    continue
                except Exception:
                    pass
            out[k] = v
        return out

    session.add(StorySession(**_from(payload["story_session"])))
    for c in payload.get("characters", []):
        session.add(UserCharacter(**_from(c)))
    for s in payload.get("scenes", []):
        session.add(Scene(**_from(s)))
    for r in payload.get("relationships", []):
        session.add(Relationship(**_from(r)))
    for i in payload.get("inventory", []):
        session.add(InventoryItem(**_from(i)))
    for i in payload.get("causes", []):
        session.add(CauseEffect(**_from(i)))
    for i in payload.get("learned_arts", []):
        session.add(LearnedArt(**_from(i)))
    for i in payload.get("status_effects", []):
        session.add(StatusEffectInstance(**_from(i)))
    for i in payload.get("faction_reputations", []):
        session.add(FactionReputation(**_from(i)))
    return session_id


async def rollback_to_turn(
    session: AsyncSession, session_id: int, turn_index: int
) -> int:
    """해당 턴 이후의 Scene을 삭제. 상태 복구는 세이브 로드로 처리."""
    await session.execute(
        delete(Scene).where(
            Scene.session_id == session_id, Scene.turn_index > turn_index
        )
    )
    story = (
        await session.execute(
            select(StorySession).where(StorySession.id == session_id)
        )
    ).scalar_one_or_none()
    if story:
        story.current_turn = turn_index
    return turn_index
