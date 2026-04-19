# Phase 1 MVP 진행 현황 보고

브랜치: `feat/mvp-initial`
기준 문서(SSOT): `MASTER_PROMPT_v3_FINAL.md`, `research.md`, `plan.md`

## 1. plan.md §7 15단계 달성도

| # | 단계 | 상태 | 주요 산출물 |
|---|---|---|---|
| 1 | 프로젝트 스캐폴드 | 완료 | `pyproject.toml`, `alembic.ini`, `migrations/`, `src/wuxia_engine/main.py` |
| 2 | 설정 시스템 | 완료 | `.env.example`, `src/wuxia_engine/settings.py`, `config/app.yaml`, `config/constants.yaml`, `config/logging.yaml` |
| 3 | DB 모델 + Alembic migration | 완료 | `src/wuxia_engine/db/models/*.py` (20+), `migrations/versions/0001_initial.py` |
| 4 | 시드 로더 | 완료 | `src/wuxia_engine/seed/loader.py`, `seed/{factions,items,locations,quests}.yaml`, `seed/{npcs,martial_arts,rules,dicts,constitution}/` |
| 5 | LLM 어댑터 + router | 완료 | `src/wuxia_engine/llm/{stub,google,anthropic,openai,base,router,schemas}.py` |
| 6 | Prompt 템플릿 4종 + partials | 완료 | `prompts/{planner,writer,state_updater,summarizer}.j2`, `prompts/partials/{status_box,npc_skeleton,output_budget}.j2` |
| 7 | Retrieval 엔진(태그+alias+BM25) | 완료 | `src/wuxia_engine/retrieval/{tag_extractor,bm25_index,retriever}.py` |
| 8 | Turn Orchestrator + output_validator | 완료 | `src/wuxia_engine/services/{turn_orchestrator,output_validator}.py` |
| 9 | Character 생성(자동 보정) + Session | 완료 | `src/wuxia_engine/services/{character_service,session_service}.py` |
| 10 | 세이브/로드(자동3 + 수동) + 롤백 | 완료 | `src/wuxia_engine/services/save_service.py` |
| 11 | REST API 전체 | 완료 | `src/wuxia_engine/api/routes_{session,character,turn,save,info,admin}.py` |
| 12 | React SPA 최소 UI | 완료 | `web/src/{App.tsx,api.ts,main.tsx,styles.css}`, `web/{index.html,vite.config.ts,tsconfig.json,package.json}` |
| 13 | 관리자 UI | **부분(백엔드만)** | `/api/v1/admin/*` 엔드포인트 구비, 프론트는 후속 PR |
| 14 | 유닛/통합 테스트 | 완료 | `tests/test_{parsers,retrieval,character_service,turn_stub}.py` — **9 passed** |
| 15 | `run_dev.sh` + README | 완료 | `scripts/run_dev.sh`, `README.md` |

> 13번 관리자 UI는 백엔드 CRUD 엔드포인트는 이미 모두 구비되어 있으며(헌법/Rule/Dict/NPC/LLM config, `X-Admin` 헤더 보호), 프론트엔드는 본 MVP PR 범위에서 제외하고 후속 PR에서 추가 예정.

## 2. 커밋 이력 (`feat/mvp-initial`)

1. `5bfe4d0 chore: bootstrap repo with SSOT docs (MASTER_PROMPT, research, plan)`
2. `76dfd33 feat(core): project scaffold, settings, DB models, alembic, LLM adapters, prompts, retrieval, schemas`
3. `544b23e feat(services+api): seed loader, turn orchestrator, character/session/save/retrieval services, REST routes`
4. `5a8610c feat(tests+ui+docs): pytest suite, React SPA minimal UI, README`

## 3. 검증 결과

- `python -m pytest` → **9 passed** (parsers, retrieval tagging, character auto-correction, stub 모드 E2E 1턴)
- `python -m ruff check src tests` → **All checks passed**
- `python -m wuxia_engine.seed.loader` → DB 시드 적재(Faction 6, NPC 3, MartialArt 6, RuleModule 10, DictionaryModule 9, Constitution 1)

## 4. 전체 트래킹 파일 목록 (git 관리, 131개)

### 루트·문서·설정
- `.env.example`
- `.gitignore`
- `README.md`
- `MASTER_PROMPT_v3_FINAL.md` (SSOT)
- `plan.md` (SSOT)
- `research.md` (SSOT)
- `pyproject.toml`
- `alembic.ini`
- `docs/PHASE1_STATUS.md` *(본 문서)*

### `config/`
- `config/app.yaml`
- `config/constants.yaml`
- `config/logging.yaml`

### `migrations/`
- `migrations/env.py`
- `migrations/script.py.mako`
- `migrations/versions/0001_initial.py`

### `prompts/` (Jinja2)
- `prompts/planner.j2`
- `prompts/writer.j2`
- `prompts/state_updater.j2`
- `prompts/summarizer.j2`
- `prompts/partials/status_box.j2`
- `prompts/partials/npc_skeleton.j2`
- `prompts/partials/output_budget.j2`

### `seed/`
- `seed/factions.yaml`
- `seed/items.yaml`
- `seed/locations.yaml`
- `seed/quests.yaml`
- `seed/constitution/constitution_v3.0.md`
- `seed/martial_arts/base.yaml`
- `seed/npcs/chunho.yaml`, `dokwang.yaml`, `nangin.yaml`
- `seed/rules/` — 10개 파일 (breakthrough_tier·breakthrough_madness·combat_judgment·status_effect·martial_acquisition·relationship_change·cause_effect·ki_exhaust·faction_reputation·death_handling)
- `seed/dicts/` — 9개 파일 (appearance·speech_style·martial_names·constitution·faction_culture·location·tier_aura·season_weather·personality)

### `src/wuxia_engine/`
```
__init__.py
main.py                        # FastAPI entrypoint
settings.py                    # Pydantic Settings (LLM_PROVIDER, retrieval α~ε 계수, 경로)
api/
  __init__.py, deps.py
  routes_session.py, routes_character.py, routes_turn.py
  routes_save.py, routes_info.py, routes_admin.py
db/
  __init__.py, base.py, session.py
  models/ — 20+개
    character.py, npc.py, faction.py
    martial_art.py, learned_art.py
    status_effect.py, relationship.py, faction_reputation.py
    cause_effect.py, inventory.py, quest.py
    story_session.py, scene.py
    breakthrough.py, progress_summary.py
    prompt_templates.py, rule_module.py, dict_module.py
    logs.py   # RetrievalLog / StateChangeLog / RelationChangeLog / CauseEffectLog
llm/
  base.py, schemas.py, router.py
  stub.py, google.py, anthropic.py, openai.py
prompts/
  jinja_env.py, builder.py, parsers.py
retrieval/
  tag_extractor.py, bm25_index.py, retriever.py
services/
  constitution_service.py, character_service.py, session_service.py
  retrieval_service.py, state_service.py
  output_validator.py, turn_orchestrator.py, save_service.py
schemas/
  character.py, turn.py, save.py, info.py, admin.py
seed/
  loader.py
utils/
  logging.py, rng.py, text.py, forbidden_words.py, yaml_io.py
```

### `tests/`
- `tests/__init__.py`, `tests/conftest.py`
- `tests/test_parsers.py` — writer 파서 + JSON 느슨 파서 4 tests
- `tests/test_retrieval.py` — 태그 추출 2 tests
- `tests/test_character_service.py` — 14종 배경 + 자동 보정 2 tests
- `tests/test_turn_stub.py` — 시드 → 세션 → 캐릭터 → 턴 1회 E2E 1 test

### `web/` (React + Vite)
- `web/package.json`, `web/tsconfig.json`, `web/vite.config.ts`, `web/index.html`
- `web/src/main.tsx`, `web/src/App.tsx`, `web/src/api.ts`, `web/src/styles.css`

### `scripts/`
- `scripts/run_dev.sh` (backend/frontend/seed/all 모드)

## 5. 설계 원칙 준수 체크리스트

- [x] 성장 스탯(stat_cheryeok/naegong/…) ↔ 현재 자원(hp_current/ki_current/mp_current/fatigue) **컬럼 분리** (plan.md T2)
- [x] 상태창 불가침 — Writer 2회 재시도 + 상태창 단독 폴백 (`output_validator.generate_writer_with_retry`)
- [x] 4단계 파이프라인 강제: Retrieval → Planner → Writer → State (`turn_orchestrator.run_turn`)
- [x] 4층 프롬프트(Constitution + Rule + Dict + Runtime) 빌더에서 조립
- [x] `LLM_PROVIDER` 단일 환경변수로 공급자 전환, 의존 패키지 미설치 시 ImportError
- [x] 기존 작품 고유 인물·세력명 금지 어휘 (`utils/forbidden_words.py`)
- [x] 비동기 전용(async/await, SQLAlchemy asyncio)
- [x] 자동 세이브 3슬롯 회전 + 수동 + 턴 롤백

## 6. 다음 작업

1. `origin/main` 초기화 → `feat/mvp-initial → main` PR 생성
2. CI 통과 확인(`git pr_checks`)
3. 후속 PR: 관리자 UI(13), 대규모 테스트, React 프로덕션 빌드 파이프라인, 실제 LLM 라이브 호출 검증, Retrieval 계수 재튜닝
