"""Info DTO (plan.md §4-6)."""

from __future__ import annotations

from pydantic import BaseModel


class NPCInfoDTO(BaseModel):
    npc_id: int
    key: str
    name: str
    faction: str | None
    tier: str
    relation_value: int
    emotion_label: str


class CauseInfoDTO(BaseModel):
    id: int
    type: str
    description: str
    used: bool


class ReputationInfoDTO(BaseModel):
    reputation: int
    factions: list[dict]


class MartialInfoDTO(BaseModel):
    key: str
    name: str
    proficiency: int


class InventoryInfoDTO(BaseModel):
    money_mun: int
    items: list[dict]


class StatusEffectInfoDTO(BaseModel):
    key: str
    stage: int
    max_stage: int
    active: bool
