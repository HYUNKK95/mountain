"""Writer 출력 검증 + 상태창 재생성 (plan.md §5-4, MASTER_PROMPT §10-3)."""

from __future__ import annotations

from dataclasses import dataclass

from ..llm.base import LLMClient, LLMRequest
from ..prompts.builder import PromptBundle
from ..prompts.parsers import WriterParseResult, parse_writer_output
from ..utils.logging import get_logger

logger = get_logger("output_validator")


@dataclass
class WriterResult:
    raw: str
    parsed: WriterParseResult
    retry_count: int


async def generate_writer_with_retry(
    client: LLMClient,
    prompt: PromptBundle,
    max_retry: int = 2,
) -> WriterResult:
    retry = 0
    last_raw = ""
    last_parsed: WriterParseResult | None = None
    while retry <= max_retry:
        resp = await client.generate(
            LLMRequest(
                step="writer",
                system=prompt.system,
                user=prompt.user,
                max_tokens=2048,
                temperature=0.7,
            )
        )
        raw = resp.text
        parsed = parse_writer_output(raw)
        last_raw = raw
        last_parsed = parsed
        if parsed.ok:
            return WriterResult(raw=raw, parsed=parsed, retry_count=retry)
        logger.warning(
            "writer_output_invalid",
            retry=retry,
            missing=parsed.missing_sections,
            has_header=parsed.has_header,
            has_divider=parsed.has_divider,
        )
        retry += 1
        prompt = PromptBundle(
            system=prompt.system,
            user=prompt.user
            + "\n\n# 재생성 요청\n상태창 필수 섹션 누락. 반드시 모든 ◈ 섹션을 포함해 전체를 다시 출력.",
        )

    # 최종 폴백: 단독 상태창 생성 (plan.md T1)
    fallback_user = (
        "다음 정보를 바탕으로 상태창만 ━━━ 구분선으로 감싸 출력하라. 서술 없이 상태창 블록만.\n"
        + prompt.user[-800:]
    )
    resp = await client.generate(
        LLMRequest(step="writer", system=prompt.system, user=fallback_user, max_tokens=1024, temperature=0.3)
    )
    parsed = parse_writer_output(resp.text)
    assert last_parsed is not None
    return WriterResult(raw=(last_raw + "\n\n" + resp.text), parsed=parsed, retry_count=retry + 1)
