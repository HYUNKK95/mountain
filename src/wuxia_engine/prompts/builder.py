"""4층 프롬프트 빌더 (plan.md §5-1, MASTER_PROMPT §10-1)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .jinja_env import get_env


@dataclass
class PromptBundle:
    system: str
    user: str


def render(template_name: str, **context: Any) -> str:
    env = get_env()
    tpl = env.get_template(template_name)
    return tpl.render(**context)


def build_planner_prompt(
    constitution: str,
    selected_modules: list[dict],
    state_summary: dict,
    user_input: str,
    previous_scene_summary: str | None,
) -> PromptBundle:
    system = constitution
    user = render(
        "planner.j2",
        selected_modules=selected_modules,
        state_summary=state_summary,
        user_input=user_input,
        previous_scene_summary=previous_scene_summary,
    )
    return PromptBundle(system=system, user=user)


def build_writer_prompt(
    constitution: str,
    selected_modules: list[dict],
    planner_json: dict,
    npc_skeletons: list[dict],
    state_summary: dict,
    budget: dict,
) -> PromptBundle:
    system = constitution
    user = render(
        "writer.j2",
        selected_modules=selected_modules,
        planner_json=planner_json,
        npc_skeletons=npc_skeletons,
        state_summary=state_summary,
        budget=budget,
    )
    return PromptBundle(system=system, user=user)


def build_state_updater_prompt(
    writer_output: str,
    planner_json: dict,
    state_summary: dict,
) -> PromptBundle:
    system = "너는 상태 업데이터다. 창작은 금지. JSON만 출력하라."
    user = render(
        "state_updater.j2",
        writer_output=writer_output,
        planner_json=planner_json,
        state_summary=state_summary,
    )
    return PromptBundle(system=system, user=user)


def build_summarizer_prompt(recent_scenes: list[dict]) -> PromptBundle:
    system = "너는 장기 기억 요약가다. 핵심 사건만 3~5문장으로 요약하라."
    user = render("summarizer.j2", recent_scenes=recent_scenes)
    return PromptBundle(system=system, user=user)
