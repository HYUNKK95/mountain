"""LLM 어댑터 인터페이스 (plan.md §1-2 Infrastructure, §5)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

Step = Literal["planner", "writer", "state", "summary"]


@dataclass
class LLMRequest:
    step: Step
    system: str
    user: str
    max_tokens: int = 4096
    temperature: float = 0.7
    json_mode: bool = False


@dataclass
class LLMResponse:
    text: str
    raw: dict | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


class LLMClient(ABC):
    provider: str

    @abstractmethod
    async def generate(self, req: LLMRequest) -> LLMResponse: ...
