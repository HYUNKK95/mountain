"""시드 로더 (plan.md §2 /seed, §7-4).

실행: `python -m wuxia_engine.seed.loader`
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from sqlalchemy import select

from ..db.models import (
    NPC,
    ConstitutionRule,
    DictionaryModule,
    Faction,
    MartialArt,
    RuleModule,
)
from ..db.session import session_scope
from ..settings import get_settings
from ..utils.yaml_io import load_yaml, load_yaml_glob


async def load_factions(seed_dir: Path) -> None:
    path = seed_dir / "factions.yaml"
    if not path.exists():
        return
    data = load_yaml(path) or []
    async with session_scope() as session:
        for item in data:
            existing = (
                await session.execute(select(Faction).where(Faction.key == item["key"]))
            ).scalar_one_or_none()
            payload = dict(
                key=item["key"],
                name=item["name"],
                classification=item.get("classification", "정파"),
                symbolic_arts=item.get("symbolic_arts"),
                traits=item.get("traits"),
                initial_relations_json=item.get("initial_relations") or {},
            )
            if existing is None:
                session.add(Faction(**payload))
            else:
                for k, v in payload.items():
                    setattr(existing, k, v)


async def load_npcs(seed_dir: Path) -> None:
    root = seed_dir / "npcs"
    if not root.exists():
        return
    items = load_yaml_glob(root, "*.yaml")
    async with session_scope() as session:
        for it in items:
            faction_key = it.get("faction_key")
            faction_id = None
            if faction_key:
                f = (
                    await session.execute(
                        select(Faction).where(Faction.key == faction_key)
                    )
                ).scalar_one_or_none()
                faction_id = f.id if f else None
            existing = (
                await session.execute(select(NPC).where(NPC.key == it["key"]))
            ).scalar_one_or_none()
            payload = dict(
                key=it["key"],
                name=it["name"],
                faction_id=faction_id,
                position=it.get("position"),
                tier=it.get("tier", "일류"),
                age=it.get("age"),
                appearance_json=it.get("appearance") or {},
                personality_json=it.get("personality") or [],
                speech_style=it.get("speech_style"),
                speech_examples_json=it.get("speech_examples") or [],
                martial_arts_json=it.get("martial_arts") or {},
                combat_style=it.get("combat_style"),
                hidden_info=it.get("hidden_info"),
                goals_json=it.get("goals") or [],
                relation_baseline=int(it.get("relation_baseline", 0)),
                locked=bool(it.get("locked", True)),
                alive=bool(it.get("alive", True)),
                last_known_location=it.get("last_known_location"),
            )
            if existing is None:
                session.add(NPC(**payload))
            else:
                for k, v in payload.items():
                    setattr(existing, k, v)


async def load_martial_arts(seed_dir: Path) -> None:
    root = seed_dir / "martial_arts"
    if not root.exists():
        return
    items: list[dict] = []
    for group in load_yaml_glob(root, "*.yaml"):
        if isinstance(group, list):
            items.extend(group)
    async with session_scope() as session:
        for it in items:
            faction_key = it.get("faction_key")
            faction_id = None
            if faction_key:
                f = (
                    await session.execute(
                        select(Faction).where(Faction.key == faction_key)
                    )
                ).scalar_one_or_none()
                faction_id = f.id if f else None
            existing = (
                await session.execute(
                    select(MartialArt).where(MartialArt.key == it["key"])
                )
            ).scalar_one_or_none()
            payload = dict(
                key=it["key"],
                name=it["name"],
                category=it.get("category", "기타"),
                grade=it.get("grade", "하품"),
                faction_id=faction_id,
                attribute=it.get("attribute"),
                max_proficiency=int(it.get("max_proficiency", 100)),
                ki_cost=int(it.get("ki_cost", 0)),
                ki_regen=int(it.get("ki_regen", 0)),
                effects_json=it.get("effects") or {},
                mastery_bonuses_json=it.get("mastery_bonuses") or {},
                requirements_json=it.get("requirements") or {},
            )
            if existing is None:
                session.add(MartialArt(**payload))
            else:
                for k, v in payload.items():
                    setattr(existing, k, v)


async def load_rule_modules(seed_dir: Path) -> None:
    root = seed_dir / "rules"
    if not root.exists():
        return
    async with session_scope() as session:
        for it in load_yaml_glob(root, "*.yaml"):
            existing = (
                await session.execute(
                    select(RuleModule).where(RuleModule.key == it["key"])
                )
            ).scalar_one_or_none()
            payload = dict(
                key=it["key"],
                name=it["name"],
                tags_json=it.get("tags") or [],
                aliases_json=it.get("aliases") or [],
                content=it.get("content", ""),
                priority=int(it.get("priority", 0)),
                active=bool(it.get("active", True)),
            )
            if existing is None:
                session.add(RuleModule(**payload))
            else:
                for k, v in payload.items():
                    setattr(existing, k, v)


async def load_dict_modules(seed_dir: Path) -> None:
    root = seed_dir / "dicts"
    if not root.exists():
        return
    async with session_scope() as session:
        for it in load_yaml_glob(root, "*.yaml"):
            existing = (
                await session.execute(
                    select(DictionaryModule).where(DictionaryModule.key == it["key"])
                )
            ).scalar_one_or_none()
            payload = dict(
                key=it["key"],
                name=it["name"],
                tags_json=it.get("tags") or [],
                aliases_json=it.get("aliases") or [],
                content=it.get("content", ""),
                active=bool(it.get("active", True)),
            )
            if existing is None:
                session.add(DictionaryModule(**payload))
            else:
                for k, v in payload.items():
                    setattr(existing, k, v)


async def load_constitution(seed_dir: Path) -> None:
    path = seed_dir / "constitution" / "constitution_v3.0.md"
    if not path.exists():
        return
    content = path.read_text(encoding="utf-8")
    async with session_scope() as session:
        existing = (
            await session.execute(
                select(ConstitutionRule).where(ConstitutionRule.version == "v3.0")
            )
        ).scalar_one_or_none()
        if existing is None:
            session.add(
                ConstitutionRule(version="v3.0", content=content, active=True)
            )
        else:
            existing.content = content
            existing.active = True


async def seed_all() -> None:
    settings = get_settings()
    seed_dir = settings.seed_dir

    # 먼저 테이블 생성 확인
    from ..db import models  # noqa: F401 — 등록
    from ..db.base import Base
    from ..db.session import get_engine

    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await load_factions(seed_dir)
    await load_npcs(seed_dir)
    await load_martial_arts(seed_dir)
    await load_rule_modules(seed_dir)
    await load_dict_modules(seed_dir)
    await load_constitution(seed_dir)


def main() -> None:
    asyncio.run(seed_all())


if __name__ == "__main__":
    main()
