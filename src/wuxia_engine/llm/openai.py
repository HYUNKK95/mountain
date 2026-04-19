"""OpenAI 어댑터."""

from __future__ import annotations

from .base import LLMClient, LLMRequest, LLMResponse


class OpenAILLMClient(LLMClient):
    provider = "openai"

    def __init__(self, api_key: str, model_by_step: dict[str, str]) -> None:
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY 미설정")
        try:
            from openai import AsyncOpenAI  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise ImportError("openai 미설치. pip install -e '.[openai]'") from exc
        self._client = AsyncOpenAI(api_key=api_key)
        self._models = model_by_step

    async def generate(self, req: LLMRequest) -> LLMResponse:  # pragma: no cover
        model_name = self._models.get(req.step) or self._models.get("writer", "gpt-4o")
        kwargs: dict = {
            "model": model_name,
            "temperature": req.temperature,
            "max_tokens": req.max_tokens,
            "messages": [
                {"role": "system", "content": req.system},
                {"role": "user", "content": req.user},
            ],
        }
        if req.json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        completion = await self._client.chat.completions.create(**kwargs)
        text = completion.choices[0].message.content or ""
        return LLMResponse(text=text, raw={"model": model_name})
