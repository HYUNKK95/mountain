"""상태·이벤트·입력에서 태그 추출 (plan.md §6-1)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# 직접 태그 매핑 표(간단 규칙). 추후 관리자 UI로 확장.
_EVENT_KEYWORDS: dict[str, list[str]] = {
    "야간잠입": ["잠입", "밤", "야간", "숨어"],
    "기습위기": ["기습", "암습", "위기"],
    "비급발견": ["비급", "책", "서책"],
    "결투예고": ["결투", "비무", "한판"],
    "세력회합": ["회합", "회의", "모임"],
    "검법전투": ["검을", "검으로", "검이"],
    "암기전투": ["암기", "비수", "표창"],
    "객잔야간": ["객잔", "객점"],
}


@dataclass
class StateTags:
    event_tags: list[str] = field(default_factory=list)
    condition_tags: list[str] = field(default_factory=list)
    relation_tags: list[str] = field(default_factory=list)
    faction_tags: list[str] = field(default_factory=list)
    scene_tags: list[str] = field(default_factory=list)
    time_tags: list[str] = field(default_factory=list)
    martial_tags: list[str] = field(default_factory=list)

    def flat(self) -> list[str]:
        return (
            self.event_tags
            + self.condition_tags
            + self.relation_tags
            + self.faction_tags
            + self.scene_tags
            + self.time_tags
            + self.martial_tags
        )


def extract_tags(
    user_input: str,
    state_summary: dict[str, Any],
    previous_tags: dict[str, Any] | None = None,
) -> StateTags:
    tags = StateTags()
    text = user_input or ""

    for tag, kws in _EVENT_KEYWORDS.items():
        if any(re.search(kw, text) for kw in kws):
            tags.event_tags.append(tag)

    loc = state_summary.get("location") or ""
    if loc:
        tags.scene_tags.append(loc[:16])

    season = state_summary.get("season")
    if season:
        tags.time_tags.append(season)

    weather = state_summary.get("weather")
    if weather:
        tags.time_tags.append(weather)

    tier = state_summary.get("tier")
    if tier:
        tags.condition_tags.append(f"경지:{tier}")

    if previous_tags:
        for k in ("event_tags", "condition_tags", "relation_tags", "faction_tags"):
            for v in previous_tags.get(k, []) or []:
                target = getattr(tags, k)
                if v not in target:
                    target.append(v)

    # 중복 제거
    for attr in tags.__dict__.keys():
        value = getattr(tags, attr)
        if isinstance(value, list):
            seen: set[str] = set()
            deduped: list[str] = []
            for v in value:
                if v not in seen:
                    seen.add(v)
                    deduped.append(v)
            setattr(tags, attr, deduped)
    return tags
