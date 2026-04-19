"""Admin DTO."""

from __future__ import annotations

from pydantic import BaseModel


class ConstitutionDTO(BaseModel):
    id: int | None = None
    version: str
    content: str
    active: bool = True


class RuleModuleDTO(BaseModel):
    id: int | None = None
    key: str
    name: str
    tags: list[str]
    aliases: list[str]
    content: str
    priority: int = 0
    active: bool = True


class DictModuleDTO(BaseModel):
    id: int | None = None
    key: str
    name: str
    tags: list[str]
    aliases: list[str]
    content: str
    active: bool = True


class LLMConfigDTO(BaseModel):
    provider: str
    planner_model: str
    writer_model: str
    state_model: str
    summary_model: str
