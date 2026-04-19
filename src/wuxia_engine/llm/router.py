"""LLM 공급자 라우터 — 환경변수 하나로 스위칭 (plan.md §1-1)."""

from __future__ import annotations

from functools import lru_cache

from ..settings import Settings, get_settings
from .base import LLMClient
from .stub import StubLLMClient


def _build_client(settings: Settings) -> LLMClient:
    if settings.llm_offline_stub:
        return StubLLMClient()

    model_by_step = {
        "planner": settings.llm_model_planner,
        "writer": settings.llm_model_writer,
        "state": settings.llm_model_state,
        "summary": settings.llm_model_summary,
    }
    provider = settings.llm_provider.lower()
    if provider == "google":
        from .google import GoogleLLMClient

        return GoogleLLMClient(settings.google_api_key, model_by_step)
    if provider == "anthropic":
        from .anthropic import AnthropicLLMClient

        return AnthropicLLMClient(settings.anthropic_api_key, model_by_step)
    if provider == "openai":
        from .openai import OpenAILLMClient

        return OpenAILLMClient(settings.openai_api_key, model_by_step)

    raise ValueError(f"Unsupported LLM_PROVIDER={provider}")


@lru_cache(maxsize=1)
def get_llm_client() -> LLMClient:
    return _build_client(get_settings())


def reset_llm_client() -> None:
    get_llm_client.cache_clear()
