"""Save/Load DTO (plan.md §4-5)."""

from __future__ import annotations

from pydantic import BaseModel


class SaveManualRequest(BaseModel):
    session_id: int
    name: str | None = None


class SaveMeta(BaseModel):
    save_id: str
    slot_type: str  # auto/manual
    session_id: int
    turn_index: int
    created_at: str
    name: str | None = None


class SaveListResponse(BaseModel):
    auto: list[SaveMeta]
    manual: list[SaveMeta]
