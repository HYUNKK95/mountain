"""Writer/Planner/State 출력 파서 (plan.md §5-4)."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

_HEADER_RE = re.compile(r"^📆.+$", re.MULTILINE)
_DIVIDER_RE = re.compile(r"━{5,}")
_STATUS_BLOCK_RE = re.compile(
    r"(【\s*상태창\s*】[\s\S]+?)(?:━{5,}|\Z)",
    re.MULTILINE,
)
_REQUIRED_SECTIONS = (
    "◈ 기본 정보",
    "◈ 현재 자원",
    "◈ 성장 스탯",
    "◈ 상태 & 무공",
    "◈ 소지 & 경제",
    "◈ 주요 인연",
)


@dataclass
class WriterParseResult:
    header: str
    narration: str
    status_box_text: str
    missing_sections: list[str]
    has_header: bool
    has_divider: bool

    @property
    def ok(self) -> bool:
        return self.has_header and self.has_divider and not self.missing_sections


def parse_writer_output(text: str) -> WriterParseResult:
    has_header = bool(_HEADER_RE.search(text))
    has_divider = bool(_DIVIDER_RE.search(text))
    status_match = _STATUS_BLOCK_RE.search(text)
    status_box_text = status_match.group(1).strip() if status_match else ""

    # narration = 헤더와 상태창 사이
    header_m = _HEADER_RE.search(text)
    header = header_m.group(0) if header_m else ""
    narration = text
    if header:
        narration = text[header_m.end():]
    if status_match:
        narration = narration[: status_match.start() - (header_m.end() if header_m else 0)]
    narration = narration.strip().strip("═").strip()

    missing = [s for s in _REQUIRED_SECTIONS if status_box_text and s not in status_box_text]
    if not status_box_text:
        missing = list(_REQUIRED_SECTIONS)

    return WriterParseResult(
        header=header,
        narration=narration,
        status_box_text=status_box_text,
        missing_sections=missing,
        has_header=has_header,
        has_divider=has_divider,
    )


_JSON_CODEBLOCK = re.compile(r"```(?:json)?\s*([\s\S]+?)```", re.IGNORECASE)


def parse_json_loose(text: str) -> dict:
    """JSON 블록을 코드펜스 포함해서 느슨하게 파싱. 실패 시 ValueError."""
    if not text:
        raise ValueError("empty text")
    t = text.strip()
    m = _JSON_CODEBLOCK.search(t)
    if m:
        t = m.group(1).strip()
    # 선행/후행 설명 제거
    first = t.find("{")
    last = t.rfind("}")
    if first == -1 or last == -1 or last < first:
        raise ValueError("no json object detected")
    candidate = t[first : last + 1]
    return json.loads(candidate)
