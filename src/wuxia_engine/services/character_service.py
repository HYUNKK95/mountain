"""Character 생성·자동 보정 (plan.md §4-3, MASTER_PROMPT §3)."""

from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import Faction, UserCharacter

# 배경별 기본 프로필 — MASTER_PROMPT §3-1 (13종)
BACKGROUND_DEFAULTS: dict[str, dict] = {
    "구대문파_내문제자": {
        "faction_key": "정파_화산파",
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 12, "oseong": 12, "sinbeop": 12, "cheryeok": 11, "naegong": 8, "maeryeok": 10, "giyeon": 10},
        "money_mun": 200,
        "location": "화산파 제자당",
        "note": "정파 문파 내문제자 출신",
    },
    "구대문파_속가제자": {
        "faction_key": "정파_화산파",
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 11, "oseong": 10, "sinbeop": 11, "cheryeok": 11, "naegong": 5, "maeryeok": 10, "giyeon": 10},
        "money_mun": 150,
        "location": "화산 산하 마을",
        "note": "속가제자, 독립 수련 가능",
    },
    "구대문파_제명제자": {
        "faction_key": None,
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 10, "oseong": 10, "sinbeop": 10, "cheryeok": 10, "naegong": 6, "maeryeok": 8, "giyeon": 12},
        "money_mun": 80,
        "location": "강호 외딴 객점",
        "note": "제명당한 전 제자",
    },
    "오대세가_적통": {
        "faction_key": "정파_남궁세가",
        "tier": "이류", "constitution": "공명지체",
        "stat": {"geungol": 14, "oseong": 13, "sinbeop": 13, "cheryeok": 13, "naegong": 15, "maeryeok": 13, "giyeon": 11},
        "money_mun": 800,
        "location": "남궁세가 본가",
        "note": "세가 적통 공자/소저",
    },
    "오대세가_방계": {
        "faction_key": "정파_남궁세가",
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 12, "oseong": 11, "sinbeop": 11, "cheryeok": 12, "naegong": 10, "maeryeok": 11, "giyeon": 10},
        "money_mun": 300,
        "location": "남궁세가 별원",
        "note": "세가 방계, 적통 못 미침",
    },
    "오대세가_서출": {
        "faction_key": "정파_남궁세가",
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 11, "oseong": 12, "sinbeop": 11, "cheryeok": 11, "naegong": 7, "maeryeok": 9, "giyeon": 12},
        "money_mun": 100,
        "location": "남궁세가 하인처소",
        "note": "서출 출신, 외압 심함",
    },
    "강호_표국무사": {
        "faction_key": "중립_천표국",
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 13, "oseong": 10, "sinbeop": 12, "cheryeok": 13, "naegong": 5, "maeryeok": 10, "giyeon": 10},
        "money_mun": 120,
        "location": "천표국 분국",
        "note": "표국 무사 — 호송 계약 보유",
    },
    "강호_유랑낭인": {
        "faction_key": None,
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 11, "oseong": 10, "sinbeop": 12, "cheryeok": 11, "naegong": 4, "maeryeok": 9, "giyeon": 13},
        "money_mun": 60,
        "location": "산서 동주 객잔",
        "note": "유랑 낭인 — 의뢰로 연명",
    },
    "강호_개방방도": {
        "faction_key": "정파_개방",
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 10, "oseong": 12, "sinbeop": 13, "cheryeok": 10, "naegong": 6, "maeryeok": 9, "giyeon": 14},
        "money_mun": 10,
        "location": "개방 분타",
        "note": "개방 말단, 정보 네트워크 접근",
    },
    "사도_사도말단": {
        "faction_key": "사도_독왕부",
        "tier": "삼류", "constitution": "독맥체",
        "stat": {"geungol": 10, "oseong": 12, "sinbeop": 11, "cheryeok": 10, "naegong": 8, "maeryeok": 8, "giyeon": 11},
        "money_mun": 200,
        "location": "운남 독왕부 외원",
        "note": "사도 말단 — 독술 수련",
    },
    "사도_마교잔당": {
        "faction_key": "사도_천마신교",
        "tier": "삼류", "constitution": "마체",
        "stat": {"geungol": 12, "oseong": 10, "sinbeop": 12, "cheryeok": 12, "naegong": 9, "maeryeok": 7, "giyeon": 11},
        "money_mun": 80,
        "location": "새외 암동",
        "note": "마교 잔당 — 정파 적대",
    },
    "특수_멸문가": {
        "faction_key": None,
        "tier": "삼류", "constitution": "공명지체",
        "stat": {"geungol": 11, "oseong": 11, "sinbeop": 11, "cheryeok": 11, "naegong": 7, "maeryeok": 8, "giyeon": 14},
        "money_mun": 40,
        "location": "폐가",
        "note": "멸문한 가문의 마지막 자손 — 복수 인과",
    },
    "특수_폐공후예": {
        "faction_key": None,
        "tier": "범인", "constitution": "공명지체",
        "stat": {"geungol": 10, "oseong": 13, "sinbeop": 10, "cheryeok": 10, "naegong": 3, "maeryeok": 9, "giyeon": 13},
        "money_mun": 30,
        "location": "외진 산장",
        "note": "폐공 고수의 후예 — 내공 결핍",
    },
    "특수_새외출신": {
        "faction_key": None,
        "tier": "삼류", "constitution": "빙정체",
        "stat": {"geungol": 13, "oseong": 10, "sinbeop": 13, "cheryeok": 13, "naegong": 8, "maeryeok": 8, "giyeon": 12},
        "money_mun": 60,
        "location": "새외 변경",
        "note": "새외 출신 — 중원 적응 필요",
    },
}


@dataclass
class CharacterBuild:
    orm: UserCharacter
    notes: list[str] = field(default_factory=list)


def _resources_from_stats(stats: dict) -> dict:
    """cheryeok/naegong → hp_max/ki_max (MASTER_PROMPT §3-3 변환 공식 근사)."""
    hp_max = 50 + stats["cheryeok"] * 5
    ki_max = max(10, stats["naegong"] * 10)
    mp_max = 50 + stats["oseong"] * 5
    return {
        "hp_max": hp_max,
        "hp_current": hp_max,
        "ki_max": ki_max,
        "ki_current": ki_max,
        "mp_max": mp_max,
        "mp_current": mp_max,
        "fatigue": 0,
    }


async def create_character(
    session: AsyncSession,
    session_id: int,
    name: str,
    gender: str,
    age: int,
    background_key: str,
    extra: dict | None = None,
) -> CharacterBuild:
    notes: list[str] = []
    default = BACKGROUND_DEFAULTS.get(background_key)
    if default is None:
        # 자동 보정: 가장 안전한 유랑낭인으로 폴백
        notes.append(f"알 수 없는 배경({background_key}) → 유랑낭인으로 자동 보정")
        background_key = "강호_유랑낭인"
        default = BACKGROUND_DEFAULTS[background_key]

    stats = dict(default["stat"])
    res = _resources_from_stats(stats)

    faction_id: int | None = None
    fk = default.get("faction_key")
    if fk:
        faction = (
            await session.execute(select(Faction).where(Faction.key == fk))
        ).scalar_one_or_none()
        if faction is None:
            notes.append(f"세력 '{fk}' 미존재 → 무소속으로 보정")
        else:
            faction_id = faction.id

    char = UserCharacter(
        session_id=session_id,
        name=name.strip() or "무명",
        gender=gender if gender in ("남", "여") else "남",
        age=max(12, min(age, 80)),
        background_key=background_key,
        background_detail=default.get("note"),
        constitution=default.get("constitution", "공명지체"),
        faction_id=faction_id,
        tier=default.get("tier", "삼류"),
        tier_progress=0,
        stat_geungol=stats["geungol"],
        stat_oseong=stats["oseong"],
        stat_sinbeop=stats["sinbeop"],
        stat_cheryeok=stats["cheryeok"],
        stat_naegong=stats["naegong"],
        stat_maeryeok=stats["maeryeok"],
        stat_giyeon=stats["giyeon"],
        hp_current=res["hp_current"],
        hp_max=res["hp_max"],
        ki_current=res["ki_current"],
        ki_max=res["ki_max"],
        mp_current=res["mp_current"],
        mp_max=res["mp_max"],
        fatigue=res["fatigue"],
        reputation=0,
        money_mun=default.get("money_mun", 100),
        current_location=default.get("location", "중원"),
    )
    if extra and extra.get("constitution"):
        char.constitution = extra["constitution"]
    session.add(char)
    await session.flush()
    return CharacterBuild(orm=char, notes=notes)


def character_to_dto(char: UserCharacter, notes: list[str] | None = None) -> dict:
    return {
        "id": char.id,
        "session_id": char.session_id,
        "name": char.name,
        "gender": char.gender,
        "age": char.age,
        "background_key": char.background_key,
        "background_detail": char.background_detail,
        "constitution": char.constitution,
        "faction_id": char.faction_id,
        "tier": char.tier,
        "tier_progress": char.tier_progress,
        "stats": {
            "근골": char.stat_geungol,
            "오성": char.stat_oseong,
            "신법": char.stat_sinbeop,
            "체력": char.stat_cheryeok,
            "내공": char.stat_naegong,
            "매력": char.stat_maeryeok,
            "기연": char.stat_giyeon,
        },
        "resources": {
            "hp_current": char.hp_current,
            "hp_max": char.hp_max,
            "ki_current": char.ki_current,
            "ki_max": char.ki_max,
            "mp_current": char.mp_current,
            "mp_max": char.mp_max,
            "fatigue": char.fatigue,
        },
        "reputation": char.reputation,
        "money_mun": char.money_mun,
        "current_location": char.current_location,
        "created_at": char.created_at.isoformat() if char.created_at else "",
        "updated_at": char.updated_at.isoformat() if char.updated_at else "",
        "auto_correction_notes": notes or [],
    }
