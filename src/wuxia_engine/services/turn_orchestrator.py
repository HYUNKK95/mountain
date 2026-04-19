"""Turn Orchestrator — 4단계 파이프라인 (plan.md §5, MASTER_PROMPT §10-2)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import NPC, Scene, StorySession, UserCharacter
from ..llm.base import LLMRequest
from ..llm.router import get_llm_client
from ..prompts.builder import (
    build_planner_prompt,
    build_state_updater_prompt,
    build_writer_prompt,
)
from ..prompts.parsers import parse_json_loose
from ..retrieval.tag_extractor import extract_tags
from ..utils.logging import get_logger
from .constitution_service import get_active_constitution
from .output_validator import generate_writer_with_retry
from .retrieval_service import retrieve_and_log
from .state_service import apply_state_update, build_state_summary

logger = get_logger("orchestrator")


@dataclass
class TurnResult:
    scene: Scene
    narration: str
    status_box_text: str
    state_diff: dict[str, Any]
    retrieval_trace: dict[str, Any]
    warnings: list[str]


async def _load_character_for_session(
    session: AsyncSession, story: StorySession
) -> UserCharacter:
    char = (
        await session.execute(
            select(UserCharacter).where(UserCharacter.session_id == story.id)
        )
    ).scalar_one_or_none()
    if char is None:
        raise ValueError(f"session {story.id}에 캐릭터가 없음")
    return char


async def _npc_skeletons_for_planner(
    session: AsyncSession, keys: list[str]
) -> list[dict]:
    if not keys:
        return []
    rows = (
        await session.execute(select(NPC).where(NPC.key.in_(keys)))
    ).scalars().all()
    return [
        {
            "key": n.key,
            "name": n.name,
            "tier": n.tier,
            "speech_style": n.speech_style or "",
            "speech_examples": list(n.speech_examples_json or [])[:3],
            "personality": list(n.personality_json or [])[:5],
        }
        for n in rows
    ]


async def run_turn(
    session: AsyncSession,
    story: StorySession,
    user_input: str,
) -> TurnResult:
    character = await _load_character_for_session(session, story)
    state_summary = await build_state_summary(session, story, character)
    constitution = await get_active_constitution(session)
    client = get_llm_client()
    warnings: list[str] = []

    # --- Step A. Retrieval ---
    turn_index = story.current_turn + 1
    scene = Scene(
        session_id=story.id,
        turn_index=turn_index,
        user_input=user_input,
        location_snapshot=character.current_location,
    )
    session.add(scene)
    await session.flush()

    tags = extract_tags(user_input, state_summary)
    top_modules = await retrieve_and_log(session, tags, user_input, scene_id=scene.id)

    selected_prompt_modules = [
        {
            "key": m.key,
            "kind": m.kind,
            "priority": m.priority,
            "tags": m.tags,
            "content": m.content,
            "name": m.name,
        }
        for m in top_modules
    ]

    # --- Step B. Planner ---
    prev_summary = None  # MVP: 직전 요약 미사용
    planner_prompt = build_planner_prompt(
        constitution=constitution,
        selected_modules=selected_prompt_modules,
        state_summary=state_summary,
        user_input=user_input,
        previous_scene_summary=prev_summary,
    )
    planner_resp = await client.generate(
        LLMRequest(
            step="planner",
            system=planner_prompt.system,
            user=planner_prompt.user,
            max_tokens=1024,
            temperature=0.5,
            json_mode=True,
        )
    )
    try:
        planner_json = parse_json_loose(planner_resp.text)
    except Exception as exc:  # noqa: BLE001
        logger.warning("planner_json_parse_fail", err=str(exc))
        warnings.append("planner_json_parse_fail")
        planner_json = {
            "scene_type": "탐색",
            "tone": "정적",
            "key_npcs": [],
            "key_event": "",
            "estimated_length": "보통",
            "state_changes_expected": {},
            "output_budget": {"narration_sentences": 8, "dialogue_lines": 1, "status_box": "reserved"},
        }

    # --- Step C. Writer + 재시도 ---
    npc_skeletons = await _npc_skeletons_for_planner(
        session, [str(k) for k in planner_json.get("key_npcs", [])]
    )
    budget = planner_json.get("output_budget", {}) or {
        "narration_sentences": 8,
        "dialogue_lines": 1,
        "status_box": "reserved",
    }
    writer_prompt = build_writer_prompt(
        constitution=constitution,
        selected_modules=selected_prompt_modules,
        planner_json=planner_json,
        npc_skeletons=npc_skeletons,
        state_summary=state_summary,
        budget=budget,
    )
    writer_res = await generate_writer_with_retry(client, writer_prompt, max_retry=2)
    if writer_res.retry_count > 2:
        warnings.append("writer_fallback_status_only")
    if writer_res.retry_count > 0:
        warnings.append(f"writer_retried_{writer_res.retry_count}")

    # --- Step D. State Update ---
    state_prompt = build_state_updater_prompt(
        writer_output=writer_res.raw,
        planner_json=planner_json,
        state_summary=state_summary,
    )
    state_resp = await client.generate(
        LLMRequest(
            step="state",
            system=state_prompt.system,
            user=state_prompt.user,
            max_tokens=1024,
            temperature=0.1,
            json_mode=True,
        )
    )
    try:
        state_update = parse_json_loose(state_resp.text)
    except Exception as exc:  # noqa: BLE001
        logger.warning("state_json_parse_fail", err=str(exc))
        warnings.append("state_json_parse_fail")
        state_update = {}

    diff = await apply_state_update(session, story, character, state_update, scene_id=scene.id)

    # Scene 업데이트
    scene.planner_json = planner_json
    scene.writer_raw = writer_res.raw
    scene.narration = writer_res.parsed.narration
    scene.status_box_text = writer_res.parsed.status_box_text
    scene.state_diff_json = diff
    scene.tags_json = {
        "event": tags.event_tags,
        "condition": tags.condition_tags,
        "scene": tags.scene_tags,
        "time": tags.time_tags,
    }
    scene.retry_count = writer_res.retry_count
    scene.character_snapshot_json = {
        "hp": [character.hp_current, character.hp_max],
        "ki": [character.ki_current, character.ki_max],
        "mp": [character.mp_current, character.mp_max],
        "tier": character.tier,
        "location": character.current_location,
    }
    story.current_turn = turn_index

    return TurnResult(
        scene=scene,
        narration=writer_res.parsed.narration,
        status_box_text=writer_res.parsed.status_box_text,
        state_diff=diff,
        retrieval_trace={
            "selected": [m.key for m in top_modules],
            "reasons": {m.key: m.reason for m in top_modules},
        },
        warnings=warnings,
    )
