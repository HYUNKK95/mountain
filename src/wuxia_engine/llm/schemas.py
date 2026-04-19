"""Planner/StateUpdater 출력 스키마 (plan.md §5-3, §5-5)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class PlannerOutputBudget(BaseModel):
    narration_sentences: int = 8
    dialogue_lines: int = 1
    status_box: str = "reserved"


class PlannerStateChange(BaseModel):
    hp_delta: int = 0
    ki_delta: int = 0
    mp_delta: int = 0
    fatigue_delta: int = 0
    relations: list[dict[str, Any]] = Field(default_factory=list)
    cause_effects: list[dict[str, Any]] = Field(default_factory=list)
    status_effects: list[dict[str, Any]] = Field(default_factory=list)
    reputation_delta: int = 0


class PlannerOutput(BaseModel):
    scene_type: str = "대화"
    tone: str = "정적"
    key_npcs: list[str] = Field(default_factory=list)
    key_event: str = ""
    estimated_length: str = "보통"
    state_changes_expected: PlannerStateChange = Field(default_factory=PlannerStateChange)
    output_budget: PlannerOutputBudget = Field(default_factory=PlannerOutputBudget)


class StateUpdateResources(BaseModel):
    hp: int = 0
    ki: int = 0
    mp: int = 0
    fatigue: int = 0


class StateUpdateOutput(BaseModel):
    resources: StateUpdateResources = Field(default_factory=StateUpdateResources)
    relations: list[dict[str, Any]] = Field(default_factory=list)
    status_effects: list[dict[str, Any]] = Field(default_factory=list)
    cause_effects: list[dict[str, Any]] = Field(default_factory=list)
    reputation: dict[str, Any] = Field(default_factory=lambda: {"delta": 0, "faction_deltas": []})
    tags_update: dict[str, Any] = Field(
        default_factory=lambda: {"add": [], "remove": []}
    )
    location: str | None = None
    time_advance_minutes: int = 0
