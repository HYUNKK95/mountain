"""Character DTO."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CharacterCreateRequest(BaseModel):
    session_id: int
    name: str = Field(min_length=1, max_length=64)
    gender: str = Field(default="남")
    age: int = Field(ge=10, le=100, default=22)
    background_key: str
    extra: dict | None = None


class CharacterDTO(BaseModel):
    id: int
    session_id: int
    name: str
    gender: str
    age: int
    background_key: str
    background_detail: str | None
    constitution: str
    faction_id: int | None
    tier: str
    tier_progress: int
    stats: dict[str, int]
    resources: dict[str, int]
    reputation: int
    money_mun: int
    current_location: str
    created_at: str
    updated_at: str
    auto_correction_notes: list[str] = Field(default_factory=list)


class StatusPanelDTO(BaseModel):
    character_id: int
    status_box_text: str
