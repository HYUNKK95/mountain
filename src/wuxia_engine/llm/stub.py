"""오프라인/테스트용 결정적 스텁 LLM (plan.md T13)."""

from __future__ import annotations

import json
from textwrap import dedent

from .base import LLMClient, LLMRequest, LLMResponse


class StubLLMClient(LLMClient):
    provider = "stub"

    async def generate(self, req: LLMRequest) -> LLMResponse:  # noqa: C901
        if req.step == "planner":
            body = {
                "scene_type": "탐색",
                "tone": "정적",
                "key_npcs": [],
                "key_event": "객잔 이층에서 낭인을 관찰한다",
                "estimated_length": "보통",
                "state_changes_expected": {
                    "hp_delta": 0,
                    "ki_delta": 0,
                    "mp_delta": -1,
                    "fatigue_delta": 1,
                    "relations": [],
                    "cause_effects": [],
                    "status_effects": [],
                    "reputation_delta": 0,
                },
                "output_budget": {
                    "narration_sentences": 6,
                    "dialogue_lines": 1,
                    "status_box": "reserved",
                },
            }
            return LLMResponse(text=json.dumps(body, ensure_ascii=False))

        if req.step == "writer":
            text = dedent(
                """\
                📆 경광(京光) 3년 | 3월 21일 | 술시 | 흐림 | 산서 동주 객잔 2층 | ☞ 강호에 독왕부의 움직임이 심상치 않다.

                ═══════════════════════════════════════

                계단을 올라서자 묵직한 등잔 기름 냄새가 뺨을 스친다. 낭인은 창가 자리에 앉아 술잔을 기울이고 있으며, 허리에 찬 도(刀)의 자루가 닳아 있다. 그는 문이 열리는 소리에도 고개를 들지 않는다. 주변 탁자의 상인들은 눈치를 살피며 입을 다문다. 바람이 들창을 긁는다. 너의 시선이 그의 소맷자락에 묻은 흑갈색 얼룩 위에 머문다. 피인지, 진흙인지, 아직은 모른다.

                "앉든가, 나가든가."

                ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                【 상태창 】

                ◈ 기본 정보
                  이름: {NAME} | 성별: {GENDER} | 나이: {AGE}
                  소속: 유랑 낭인 | 경지: 삼류 | 체질: 공명지체

                ◈ 현재 자원
                  생명력  98 / 100  [██████████] 98%
                  기력    10 / 10   [██████████] 100%
                  정신력  99 / 100  [██████████] 99%
                  피로도  1 / 100

                ◈ 성장 스탯
                  근골 12  오성 11  신법 12  체력 11
                  내공 1   매력 10  기연 10

                ◈ 상태 & 무공
                  상태이상: 없음
                  주요 무공: 기초 보법(5%)

                ◈ 소지 & 경제
                  소지금: 120문  강호명성: 0(중립)
                  인과: 없음
                  주요 소지품: 낡은 도(刀), 여벌 옷

                ◈ 주요 인연
                  없음
                ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                """
            )
            return LLMResponse(text=text)

        if req.step == "state":
            body = {
                "resources": {"hp": 0, "ki": 0, "mp": -1, "fatigue": 1},
                "relations": [],
                "status_effects": [],
                "cause_effects": [],
                "reputation": {"delta": 0, "faction_deltas": []},
                "tags_update": {"add": ["객잔야간", "낭인관찰"], "remove": []},
                "location": "산서 동주 객잔 2층",
                "time_advance_minutes": 10,
            }
            return LLMResponse(text=json.dumps(body, ensure_ascii=False))

        if req.step == "summary":
            return LLMResponse(text="최근 객잔에서 낭인을 관찰하며 정보를 모으는 중.")

        return LLMResponse(text="")
