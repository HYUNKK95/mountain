"""Google Gemini 어댑터 (plan.md §1-2, MASTER_PROMPT §0-2).

환경에 `google-generativeai` 미설치 시 ImportError를 명확히 발생시키고,
오프라인 스텁 모드가 아닌 환경에서 `GOOGLE_API_KEY`가 없으면 RuntimeError.
"""

from __future__ import annotations

from .base import LLMClient, LLMRequest, LLMResponse


class GoogleLLMClient(LLMClient):
    provider = "google"

    def __init__(self, api_key: str, model_by_step: dict[str, str]) -> None:
        if not api_key:
            raise RuntimeError("GOOGLE_API_KEY 미설정")
        try:
            import google.generativeai as genai  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise ImportError(
                "google-generativeai 미설치. pip install -e '.[google]'"
            ) from exc
        genai.configure(api_key=api_key)
        self._genai = genai
        self._models = model_by_step

    async def generate(self, req: LLMRequest) -> LLMResponse:  # pragma: no cover — 실제 IO
        model_name = self._models.get(req.step) or self._models.get("writer", "gemini-2.5-pro")
        model = self._genai.GenerativeModel(
            model_name=model_name,
            system_instruction=req.system,
            generation_config={
                "max_output_tokens": req.max_tokens,
                "temperature": req.temperature,
                "response_mime_type": "application/json" if req.json_mode else "text/plain",
            },
        )
        resp = await model.generate_content_async(req.user)
        text = getattr(resp, "text", "") or ""
        return LLMResponse(text=text, raw={"model": model_name})
