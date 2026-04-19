"""Anthropic Claude 어댑터."""

from __future__ import annotations

from .base import LLMClient, LLMRequest, LLMResponse


class AnthropicLLMClient(LLMClient):
    provider = "anthropic"

    def __init__(self, api_key: str, model_by_step: dict[str, str]) -> None:
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY 미설정")
        try:
            import anthropic  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise ImportError(
                "anthropic 미설치. pip install -e '.[anthropic]'"
            ) from exc
        self._client = anthropic.AsyncAnthropic(api_key=api_key)
        self._models = model_by_step

    async def generate(self, req: LLMRequest) -> LLMResponse:  # pragma: no cover
        model_name = self._models.get(req.step) or self._models.get("writer", "claude-sonnet-4-6")
        msg = await self._client.messages.create(
            model=model_name,
            max_tokens=req.max_tokens,
            temperature=req.temperature,
            system=req.system,
            messages=[{"role": "user", "content": req.user}],
        )
        text = "".join(
            block.text for block in msg.content if getattr(block, "type", "") == "text"
        )
        return LLMResponse(text=text, raw={"model": model_name})
