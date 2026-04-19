"""Turn DTO (plan.md §4-8)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TurnRequest(BaseModel):
    session_id: int
    user_input: str = Field(min_length=1)


class TurnResponse(BaseModel):
    scene_id: int
    turn_index: int
    narration: str
    status_box_text: str
    state_diff: dict[str, Any] = Field(default_factory=dict)
    retrieval_trace: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)


class SceneDetailDTO(BaseModel):
    scene_id: int
    turn_index: int
    user_input: str
    planner_json: dict
    writer_raw: str
    narration: str
    status_box_text: str
    state_diff: dict
