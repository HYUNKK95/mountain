"""Turn API (plan.md §4-8)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import Scene, StorySession
from ..schemas.turn import TurnRequest, TurnResponse
from ..services.save_service import save_snapshot
from ..services.turn_orchestrator import run_turn
from .deps import get_session

router = APIRouter(prefix="/turns", tags=["turn"])


@router.post("", response_model=TurnResponse)
async def run_turn_api(
    body: TurnRequest, db: AsyncSession = Depends(get_session)
) -> TurnResponse:
    story = (
        await db.execute(
            select(StorySession).where(StorySession.id == body.session_id)
        )
    ).scalar_one_or_none()
    if story is None:
        raise HTTPException(404, "session not found")

    result = await run_turn(db, story, body.user_input)
    await db.flush()
    # 자동 세이브(플러시 후 데이터 가시성 확보)
    await db.commit()
    try:
        await save_snapshot(db, body.session_id, auto=True)
    except Exception:  # noqa: BLE001
        # 자동 세이브 실패는 비치명적
        pass

    return TurnResponse(
        scene_id=result.scene.id,
        turn_index=result.scene.turn_index,
        narration=result.narration,
        status_box_text=result.status_box_text,
        state_diff=result.state_diff,
        retrieval_trace=result.retrieval_trace,
        warnings=result.warnings,
    )


@router.get("/{scene_id}")
async def get_scene(
    scene_id: int, db: AsyncSession = Depends(get_session)
) -> dict:
    sc = (await db.execute(select(Scene).where(Scene.id == scene_id))).scalar_one_or_none()
    if sc is None:
        raise HTTPException(404, "scene not found")
    return {
        "scene_id": sc.id,
        "turn_index": sc.turn_index,
        "user_input": sc.user_input,
        "planner_json": sc.planner_json,
        "narration": sc.narration,
        "status_box_text": sc.status_box_text,
        "state_diff": sc.state_diff_json,
        "tags": sc.tags_json,
    }


@router.get("/by-session/{session_id}")
async def list_scenes_for_session(
    session_id: int, db: AsyncSession = Depends(get_session)
) -> list[dict]:
    rows = (
        await db.execute(
            select(Scene).where(Scene.session_id == session_id).order_by(Scene.turn_index)
        )
    ).scalars().all()
    return [
        {
            "scene_id": s.id,
            "turn_index": s.turn_index,
            "user_input": s.user_input,
            "narration": s.narration,
            "status_box_text": s.status_box_text,
        }
        for s in rows
    ]
