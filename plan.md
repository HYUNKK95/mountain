# plan.md
## 정통 무협 인터랙티브 스토리 엔진 — 설계 계획서

> 단일 진실원본: `MASTER_PROMPT_v3_FINAL.md`
> 본 문서는 `research.md` 분석에 기반한 **구현 전 설계 계획**. 승인 후에만 구현 시작.

---

## 1. 전체 아키텍처 설계

### 1-1. 아키텍처 원칙
- **모놀리식 로컬 서비스**(1인 사용 전제) — 마이크로서비스 금지.
- **계층 분리**: 프레젠테이션 / 애플리케이션(유스케이스) / 도메인 / 인프라(DB·LLM·Retrieval).
- **프롬프트 4층 분리 강제**: Constitution → Rule Modules → Dictionary Modules → Runtime State.
- **LLM 4단계 파이프라인 강제**: Retrieval → Planner → Writer → State Update.
- **상태창 불가침**: Writer 출력 검증 + 자동 재시도 + 최소 상태창 단독 출력.
- **공급자 독립**: `LLM_PROVIDER` 환경변수 하나로 Google/Anthropic/OpenAI 스위칭.
- **DB 로컬 고정**: SQLite + SQLAlchemy + Alembic. 외부 DB 금지.

### 1-2. 논리 구성도

```
┌──────────────────────────────────────────────────────────────┐
│  Presentation Layer                                          │
│  ├─ React SPA (Vite)  ─ 채팅/상태창/관리자 탭                │
│  └─ FastAPI REST + SSE (LLM 스트리밍 선택)                   │
├──────────────────────────────────────────────────────────────┤
│  Application Layer (Use Cases)                               │
│  ├─ CharacterCreationService    ├─ TurnOrchestrator          │
│  ├─ SaveLoadService             ├─ AdminService              │
│  └─ InfoQueryService                                         │
├──────────────────────────────────────────────────────────────┤
│  Domain Layer                                                │
│  ├─ Entities (UserCharacter, NPC, Faction, MartialArt, ...)  │
│  ├─ Rules (Cultivation, Combat, StatusEffect, Cause, ...)    │
│  └─ Prompt Engine (Constitution/Rule/Dict/Runtime 병합)       │
├──────────────────────────────────────────────────────────────┤
│  Infrastructure Layer                                        │
│  ├─ SQLite via SQLAlchemy + Alembic                          │
│  ├─ LLM Adapters (google / anthropic / openai)               │
│  ├─ Retrieval Engine (tag + alias + BM25)                    │
│  ├─ Prompt Template Store (Jinja2 + DB)                      │
│  └─ Logger (structlog) + RNG(seed)                           │
└──────────────────────────────────────────────────────────────┘
```

### 1-3. 턴 처리 시퀀스

```
[User Input]
    │
    ▼
TurnOrchestrator.handle_turn(user_input)
    │
    ├─ 1. 세션/캐릭터 로드 + 상태 태그 추출(state_tags 생성)
    ├─ 2. Retrieval 호출 → 후보 모듈 스코어링 → 상위 5개 선택 + 로그 저장
    ├─ 3. Planner 프롬프트 빌드 → LLM(Planner 모델) → 장면 계획 JSON 파싱
    ├─ 4. Writer 프롬프트 빌드(Planner JSON + Constitution + 모듈 + NPC 골격)
    │     → LLM(Writer 모델) → 서술+상태창 파싱
    │     │
    │     └─ 상태창 누락/부정합 → 재시도(최대 2회) → 실패 시 최소 상태창 단독 호출
    ├─ 5. State Updater 호출(Writer 출력 파싱물) → LLM(State 모델) → 변경 JSON
    ├─ 6. DB 트랜잭션으로 상태·관계·인과·명성·상태이상·태그·자원 갱신
    ├─ 7. Scene 저장(Planner JSON, Writer raw, 변경 diff)
    ├─ 8. 자동 세이브 슬롯 순환 업데이트
    └─ 9. 결과 반환(서술 본문 + 상태창 블록 + 파생 이벤트 요약)
```

### 1-4. 비동기 처리
- FastAPI는 `async def` + `httpx.AsyncClient` 사용.
- SQLAlchemy는 `asyncio` 모드 사용(aiosqlite).
- 동시성 1(단일 유저)이지만 LLM IO 블로킹 방지 목적.

### 1-5. 구성 파일
- `.env`: LLM_PROVIDER, 모델명 4종, API 키 3종, DB 경로, Retrieval 파라미터.
- `config/app.yaml`: 출력 예산 기본값, 재시도 횟수, 금지어 리스트, 슬롯 수, 시즌/시간 규칙.

---

## 2. 디렉토리 구조 (전체 파일 트리)

> 루트 이름은 가칭 `wuxia-engine/` (최종 네이밍은 승인 후 확정).

```
wuxia-engine/
├── README.md
├── MASTER_PROMPT_v3_FINAL.md         # 원본 사본(SSOT)
├── research.md
├── plan.md
├── .env.example
├── pyproject.toml                    # uv/pip 호환
├── alembic.ini
├── config/
│   ├── app.yaml
│   ├── logging.yaml
│   └── constants.yaml                # 경지계수, 구간표, 가격표
│
├── data/                             # 런타임 전용(gitignore)
│   ├── game.db
│   ├── saves/
│   │   ├── auto/slot_1.json
│   │   ├── auto/slot_2.json
│   │   ├── auto/slot_3.json
│   │   └── manual/*.json
│   └── logs/
│       ├── retrieval.log
│       ├── state_change.log
│       └── relation_change.log
│
├── seed/                             # APPENDIX 시드 데이터(읽기 전용)
│   ├── constitution.md
│   ├── factions.yaml                 # 16+ 세력
│   ├── npcs/*.yaml                   # 10+ NPC 카드
│   ├── martial_arts/*.yaml           # 30+ 무공
│   ├── items/*.yaml                  # 20+ 아이템
│   ├── rule_modules/*.yaml           # 10+ Rule
│   ├── dict_modules/
│   │   ├── dict_appearance.yaml
│   │   ├── dict_personality.yaml
│   │   ├── dict_speech_style.yaml
│   │   └── dict_martial_names.yaml
│   ├── quests/*.yaml                 # 5+ 퀘스트
│   └── locations.yaml                # 10 지명
│
├── prompts/                          # Jinja2 템플릿
│   ├── planner.j2
│   ├── writer.j2
│   ├── state_updater.j2
│   ├── summarizer.j2
│   └── partials/
│       ├── npc_skeleton.j2
│       ├── status_box.j2
│       └── output_budget.j2
│
├── migrations/                       # Alembic
│   └── versions/...
│
├── src/wuxia_engine/
│   ├── __init__.py
│   ├── main.py                       # FastAPI entry
│   ├── settings.py                   # pydantic-settings
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py
│   │   ├── routes_session.py
│   │   ├── routes_character.py
│   │   ├── routes_turn.py
│   │   ├── routes_save.py
│   │   ├── routes_info.py
│   │   └── routes_admin.py
│   ├── services/
│   │   ├── character_creation.py
│   │   ├── turn_orchestrator.py
│   │   ├── save_load.py
│   │   ├── info_query.py
│   │   └── admin.py
│   ├── domain/
│   │   ├── character.py              # UserCharacter 계산식
│   │   ├── cultivation.py            # 경지 돌파 규칙
│   │   ├── combat.py                 # 전투 판정
│   │   ├── status_effects.py
│   │   ├── relationships.py
│   │   ├── cause_effect.py
│   │   ├── reputation.py
│   │   ├── economy.py
│   │   ├── time_weather.py
│   │   └── martial_arts.py
│   ├── pipeline/
│   │   ├── orchestrator.py           # 4단계 파이프라인 제어
│   │   ├── planner.py
│   │   ├── writer.py
│   │   ├── state_updater.py
│   │   └── output_validator.py       # 상태창 검증·재시도
│   ├── retrieval/
│   │   ├── engine.py                 # 태그+alias+BM25
│   │   ├── tag_extractor.py
│   │   ├── scorer.py
│   │   └── loader.py                 # Rule/Dict Module 적재
│   ├── prompts/
│   │   ├── builder.py                # 4층 병합
│   │   ├── jinja_env.py
│   │   └── parsers.py                # 상태창/JSON 파싱
│   ├── llm/
│   │   ├── base.py                   # LLMClient 인터페이스
│   │   ├── google.py
│   │   ├── anthropic.py
│   │   ├── openai.py
│   │   ├── router.py                 # provider 스위칭
│   │   └── schemas.py                # Planner/State 출력 스키마
│   ├── db/
│   │   ├── base.py
│   │   ├── session.py                # async engine
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── character.py
│   │   │   ├── npc.py
│   │   │   ├── faction.py
│   │   │   ├── martial_art.py
│   │   │   ├── learned_art.py
│   │   │   ├── status_effect.py
│   │   │   ├── relationship.py
│   │   │   ├── faction_reputation.py
│   │   │   ├── cause_effect.py
│   │   │   ├── inventory.py
│   │   │   ├── quest.py
│   │   │   ├── story_session.py
│   │   │   ├── scene.py
│   │   │   ├── breakthrough.py
│   │   │   ├── progress_summary.py
│   │   │   ├── prompt_templates.py
│   │   │   ├── rule_module.py
│   │   │   ├── dict_module.py
│   │   │   └── logs.py
│   │   └── repositories/
│   │       ├── character_repo.py
│   │       ├── npc_repo.py
│   │       ├── scene_repo.py
│   │       ├── module_repo.py
│   │       └── log_repo.py
│   ├── seeders/
│   │   ├── __init__.py
│   │   ├── load_factions.py
│   │   ├── load_npcs.py
│   │   ├── load_martial_arts.py
│   │   ├── load_items.py
│   │   ├── load_rule_modules.py
│   │   ├── load_dict_modules.py
│   │   ├── load_quests.py
│   │   └── load_locations.py
│   ├── utils/
│   │   ├── logging.py
│   │   ├── rng.py
│   │   ├── forbidden_words.py
│   │   └── text.py
│   └── schemas/                      # Pydantic DTO
│       ├── character.py
│       ├── turn.py
│       ├── save.py
│       ├── admin.py
│       └── info.py
│
├── web/                              # React SPA
│   ├── index.html
│   ├── vite.config.ts
│   ├── package.json
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── api/client.ts
│   │   ├── components/
│   │   │   ├── ChatView.tsx
│   │   │   ├── StatusPanel.tsx
│   │   │   ├── CharacterCreationForm.tsx
│   │   │   ├── SaveSlotManager.tsx
│   │   │   └── AdminPanel/
│   │   │       ├── ConstitutionEditor.tsx
│   │   │       ├── RuleModuleEditor.tsx
│   │   │       ├── DictModuleEditor.tsx
│   │   │       ├── NPCEditor.tsx
│   │   │       ├── MartialArtEditor.tsx
│   │   │       └── DebugTools.tsx
│   │   └── styles/
│   └── ...
│
├── scripts/
│   ├── init_db.py
│   ├── seed_all.py
│   ├── run_dev.sh
│   └── export_session.py
│
└── tests/
    ├── unit/
    │   ├── test_cultivation.py
    │   ├── test_combat.py
    │   ├── test_status_effects.py
    │   ├── test_retrieval.py
    │   ├── test_prompt_parser.py
    │   ├── test_llm_router.py
    │   └── test_character_autocorrect.py
    ├── integration/
    │   ├── test_turn_pipeline.py
    │   └── test_save_load.py
    └── fixtures/
```

---

## 3. 데이터 모델 설계 (ERD 수준)

### 3-1. 엔티티 관계 요약
- `StorySession 1—N Scene`, `StorySession 1—1 UserCharacter`.
- `UserCharacter 1—N LearnedArt N—1 MartialArt`.
- `UserCharacter 1—N StatusEffect`.
- `UserCharacter 1—N Relationship N—1 NPC`.
- `UserCharacter 1—N FactionReputation N—1 Faction`.
- `UserCharacter 1—N CauseEffect (opt) N—1 NPC / Faction`.
- `UserCharacter 1—N InventoryItem`.
- `UserCharacter 1—N ActiveQuest`.
- `Scene 1—N StateChangeLog / RelationChangeLog / CauseEffectLog / RetrievalLog`.
- `RuleModule`/`DictionaryModule`/`PromptTemplate`/`ConstitutionRule`는 독립 테이블(N:N 태그).
- `NPC N—1 Faction`, `MartialArt N—1 Faction`.

### 3-2. 핵심 필드 (주요 엔티티만)

#### UserCharacter
- id(PK), session_id(FK), name, gender, age, background_key, background_detail
- constitution(체질 enum), faction_id(nullable)
- tier(경지 enum), tier_progress
- stat_geungol, stat_oseong, stat_sinbeop, stat_cheryeok, stat_naegong, stat_maeryeok, stat_giyeon  ← 성장 스탯(1~1000)
- hp_current, hp_max, ki_current, ki_max, mp_current, mp_max, fatigue  ← 현재 자원
- reputation(강호 명성 0~1000)
- money_mun(BIGINT)
- current_location, current_scene_tag
- created_at, updated_at

> ⚠️ 성장스탯 `stat_cheryeok`/`stat_naegong`과 현재자원 `hp_*`/`ki_*`는 컬럼 자체를 분리. 혼동 원천 차단.

#### NPC
- id(PK), name, faction_id(FK), position, tier, age
- appearance_json, personality_json, speech_style, speech_examples_json
- martial_arts_json, combat_style, hidden_info
- goals_json, relation_baseline, first_scene_id, locked(bool, default true)
- alive(bool), last_known_location, last_updated_scene

#### Faction
- id(PK), name, classification(구대문파/오대세가/마도/사도오패/새외/중립/연맹)
- symbolic_arts, traits, initial_relations_json, alive_status

#### MartialArt
- id(PK), name, category, grade, faction_id(nullable), attribute
- max_proficiency(default 100), ki_cost, ki_regen
- effects_json, mastery_bonuses_json
- requirements_json (min_neikong_stat, min_tier, min_constitution, prerequisite_arts, acquisition_path, incompatible_arts)

#### LearnedArt
- id(PK), character_id(FK), martial_art_id(FK), proficiency, learned_at, learn_path

#### StatusEffect (instance)
- id(PK), character_id(FK), effect_key, stage, max_stage
- per_turn_effect_json, stat_penalty_json
- worsen_trigger_json, cure_condition_json
- applied_scene_id, active(bool)

#### Relationship
- id(PK), character_id(FK), npc_id(FK)
- relation_value(INT, -100~+100), emotion_label, relation_type
- trust_depth, shared_secrets_json, shared_events_json
- hidden_flag, debt_to_player_json, player_debt_json
- last_known_location, last_updated_scene_id, unique(character_id, npc_id)

#### FactionReputation
- id(PK), character_id(FK), faction_id(FK), value(-100~+100), updated_at, unique(...)

#### CauseEffect
- id(PK), character_id(FK), type(enum 은/원/업/연/채), description
- involved_npc_id(nullable), faction_id(nullable)
- potential_event, trigger_condition_json, trigger_priority
- expiry(nullable), used(bool), created_scene_id

#### InventoryItem
- id(PK), character_id(FK), item_key, qty, durability, meta_json(equipped slot 포함)

#### ActiveQuest
- id(PK), character_id(FK), quest_key, status(수락/진행/완료/실패), progress_json, reward_json

#### StorySession
- id(PK), title, started_at, current_turn, current_day, current_season, current_weather
- rng_seed(BIGINT), llm_provider, planner_model, writer_model, state_model, summary_model
- meta_json

#### Scene
- id(PK), session_id(FK), turn_index(INT), started_at
- user_input(TEXT), planner_json, writer_raw(TEXT), status_box_text(TEXT)
- state_diff_json, tags_json
- retry_count, cost_tokens_json

#### BreakthroughAttempt
- id(PK), character_id(FK), from_tier, to_tier, result(성공/실패/주화입마/내상/폐공)
- context_json, scene_id

#### ProgressSummary
- id(PK), session_id(FK), up_to_turn, summary_text, key_events_json, created_at

#### Prompt 관련
- `ConstitutionRule(id, version, content, active, updated_at)`
- `RuleModule(id, key, name, tags_json, aliases_json, content, priority, active)`
- `DictionaryModule(id, key, name, tags_json, aliases_json, content, active)`
- `PromptTemplate(id, step(planner/writer/state/summary), version, jinja_body, active)`

#### 로그
- `RetrievalLog(id, scene_id, candidates_json, selected_keys_json, reasons_json)`
- `StateChangeLog(id, scene_id, field_path, old_value, new_value, reason)`
- `RelationChangeLog(id, scene_id, npc_id, old_value, new_value, reason)`
- `CauseEffectLog(id, scene_id, cause_id, action(생성/발동/종료))`

### 3-3. 인덱스·제약
- `Relationship (character_id, npc_id)` unique.
- `FactionReputation (character_id, faction_id)` unique.
- `Scene (session_id, turn_index)` unique, 인덱스.
- `RuleModule.tags_json` — SQLite JSON1 가상컬럼 + 인덱스 또는 별도 `rule_module_tag(rule_id, tag)` 테이블.
- 모든 FK ON DELETE 정책은 세션 단위 soft-delete 기본.

### 3-4. 세이브 전략
- **자동 세이브 슬롯 3**: 매 턴 SQLite 백업(`VACUUM INTO`) + 최신 JSON 스냅샷.
- **수동 세이브 무제한**: `data/saves/manual/*.json`.
- **롤백**: Scene 단위 DB 스냅샷으로 복원. CauseEffect.used 플래그 복구.

---

## 4. API 명세

### 4-1. 공통
- Base URL: `http://localhost:8000/api/v1`
- 응답 포맷: JSON. 에러 `{code, message, details}`.
- 인증: 없음(로컬 단일 사용자). 단 관리자 엔드포인트는 `X-Admin: 1` 헤더로 단순 플래그.

### 4-2. 세션

| Method | Path | Body/Query | 응답 |
|---|---|---|---|
| POST | `/sessions` | `{title?}` | `StorySessionDTO` |
| GET | `/sessions/current` | — | 현재 활성 세션 |
| POST | `/sessions/{id}/activate` | — | 활성화 |
| DELETE | `/sessions/{id}` | — | 삭제 |

### 4-3. 캐릭터

| Method | Path | Body | 응답 |
|---|---|---|---|
| POST | `/characters` | `{session_id, name, gender, age, background_key, extra?}` | 자동 보정 결과 포함 캐릭터 |
| GET | `/characters/{id}` | — | 캐릭터 전체 상태 |
| GET | `/characters/{id}/status-panel` | — | 상태창 렌더용 요약 |

### 4-4. 턴 (핵심)

| Method | Path | Body | 응답 |
|---|---|---|---|
| POST | `/turns` | `{session_id, user_input}` | `{scene_id, narration, status_box_text, state_diff, retrieval_trace, warnings}` |
| GET | `/turns?session_id=&limit=N` | — | 최근 N턴 목록 |
| GET | `/turns/{scene_id}` | — | 장면 상세(Planner JSON, Writer raw, diff) |
| POST | `/turns/{scene_id}/rollback` | — | 해당 장면으로 롤백 |

**턴 요청 처리**는 §1-3 시퀀스대로. 스트리밍이 필요하면 `GET /turns/stream?session_id=...`(SSE)로 Writer 단계 토큰 스트리밍 제공(선택).

### 4-5. 세이브/로드

| Method | Path | Body | 응답 |
|---|---|---|---|
| POST | `/saves/manual` | `{session_id, name?}` | save meta |
| GET | `/saves?session_id=` | — | 슬롯 리스트(자동3 + 수동N) |
| POST | `/saves/{save_id}/load` | — | 로드 결과 |
| POST | `/saves/export` | `{session_id}` | JSON 내보내기 |
| POST | `/saves/import` | 파일 | 세션 복원 |

### 4-6. 정보 조회

| Method | Path | 응답 |
|---|---|---|
| GET | `/info/npcs?character_id=` | 관계 포함 NPC 목록 |
| GET | `/info/causes?character_id=` | 활성/완료 인과 |
| GET | `/info/reputation?character_id=` | 강호명성+세력 평판 |
| GET | `/info/martials?character_id=` | 학습 무공+숙련도 |
| GET | `/info/inventory?character_id=` | 소지품·경제 |
| GET | `/info/status-effects?character_id=` | 상태이상 상세 |

### 4-7. 관리자

| Method | Path | 설명 |
|---|---|---|
| GET/PUT | `/admin/constitution` | 헌법 조회/편집 |
| GET/POST/PUT/DELETE | `/admin/rule-modules` | Rule CRUD |
| GET/POST/PUT/DELETE | `/admin/dict-modules` | Dict CRUD |
| GET/POST/PUT/DELETE | `/admin/prompt-templates` | 단계별 템플릿 |
| GET/PUT | `/admin/llm-config` | 공급자·모델명·파라미터 |
| GET/POST/PUT/DELETE | `/admin/npcs` | NPC CRUD(locked 해제 필요) |
| GET/POST/PUT/DELETE | `/admin/martial-arts` | 무공 CRUD |
| GET/POST/PUT/DELETE | `/admin/items` | 아이템 CRUD |
| GET | `/admin/logs/retrieval?scene_id=` | Retrieval 로그 |
| GET | `/admin/logs/state-change?scene_id=` | 상태 변화 로그 |
| GET | `/admin/logs/relation-change?character_id=` | 관계 로그 |
| POST | `/admin/test-play` | 빠른 상황 설정(디버그) |

### 4-8. 입력/출력 스키마 대표 예

```json
// POST /turns 요청
{
  "session_id": "sess_01",
  "user_input": "객잔 이층으로 올라가 그 낭인을 주시한다."
}

// 응답
{
  "scene_id": "scene_0123",
  "narration": "[서술 텍스트]",
  "status_box_text": "【 상태창 】 ...",
  "state_diff": {
    "hp": {"before": 87, "after": 85},
    "mp": {"before": 60, "after": 55},
    "tags_added": ["객잔야간", "낭인주시"],
    "relations": [{"npc_id": "npc_042", "before": 20, "after": 25, "reason": "호기심 공유"}]
  },
  "retrieval_trace": {
    "selected": ["rule_combat_judgment", "dict_speech_style", "dict_tier_aura"],
    "reasons": {"rule_combat_judgment": "event_tag=결투예고"}
  },
  "warnings": []
}
```

---

## 5. 프롬프트 파이프라인 설계 (4단계 상세)

### 5-1. 공통 전제
- **4층 적재 순서** (상위→하위):
  1. Constitution(System 메시지, 불변)
  2. Rule Modules(선택된 것만)
  3. Dictionary Modules(선택된 것만)
  4. Runtime State 요약(캐릭터 골격 + 관련 NPC id+골격 + 직전 장면 요약)
- 각 단계는 Jinja2 템플릿으로 빌드. DB `PromptTemplate` 활성 버전을 사용(없으면 파일 fallback).
- 공급자별 차이(JSON mode, stop_sequences)는 LLM 어댑터에서 흡수.

### 5-2. Step A — Retrieval (§6 상세)
- 입력: `state_tags`(event/condition/relation/faction/scene/time/martial) + 직전 Scene 이벤트 태그.
- 출력: 선택된 Rule/Dict 모듈 리스트(기본 5개) + 선택 이유 로그.
- LLM 호출 없음(결정적 로직).

### 5-3. Step B — Planner (Gemini 2.5 Pro / Claude Sonnet 4.6 / GPT-4o)
- 모델 역할: 장면 설계. JSON 강제.
- 출력 스키마:
```json
{
  "scene_type": "전투|탐색|대화|수련|이동|사건|휴식",
  "tone": "긴장|정적|냉엄|해학|비장 등",
  "key_npcs": ["npc_id", "..."],
  "key_event": "한 줄 요약",
  "estimated_length": "짧음|보통|긺",
  "state_changes_expected": {
    "hp_delta": 0, "ki_delta": 0, "mp_delta": 0, "fatigue_delta": 0,
    "relations": [{"npc_id":"...","delta":0,"reason":"..."}],
    "cause_effects": [{"type":"은|원|업|연|채","desc":"..."}],
    "status_effects": [{"key":"독상","stage_delta":0}],
    "reputation_delta": 0
  },
  "output_budget": {
    "narration_sentences": 8,
    "dialogue_lines": 1,
    "status_box": "reserved"
  }
}
```
- 검증: JSON 파싱 실패 시 1회 재시도(더 엄격한 시스템 지시).

### 5-4. Step C — Writer
- 입력: Planner JSON + Constitution + 선택 모듈 + NPC 골격(id, name, tier, speech_examples).
- 제약:
  - 서술 문장 ≤ `narration_sentences`
  - 핵심 대사 ≤ `dialogue_lines`
  - 반드시 포맷: 헤더 `📆 …` → 서술 → 선택적 대사 → `━━━…` → `【 상태창 】` 블록
  - 상태창 필수 필드 전부 포함.
- 출력 파싱기(`pipeline/output_validator.py`):
  1. 헤더 정규식 검증
  2. `━━━` 구분자 존재
  3. 상태창 블록 내 `◈ 현재 자원`, `◈ 성장 스탯`, `◈ 상태 & 무공`, `◈ 소지 & 경제`, `◈ 주요 인연` 필드 존재
  4. 금지어 검출(기존 작품 인물/세력명 치환 or 경고)
- 재시도 전략:
  - 1차 실패 → "상태창을 포함하여 다시" 지시 + 서술 축약 요청.
  - 2차 실패 → **상태창 단독 생성 서브 호출** + 기존 서술과 결합.
  - 여전히 실패 → 최소 상태창(템플릿 기반)을 서버측에서 자동 합성.

### 5-5. Step D — State Updater (Gemini Flash / Haiku / 4o-mini)
- 입력: Writer 출력 + Planner 기대 변화 + 현재 상태 요약.
- JSON 강제 출력:
```json
{
  "resources": {"hp": -2, "ki": -5, "mp": 0, "fatigue": +3},
  "relations": [{"npc_id":"npc_042","delta":+5,"new_label":"흥미","reason":"..."}],
  "status_effects": [{"key":"독상","stage":2,"action":"apply|worsen|cure"}],
  "cause_effects": [{"id":null,"type":"은","desc":"...","action":"create|trigger|expire"}],
  "reputation": {"delta": 0, "faction_deltas": [{"faction":"천검문","delta":+3}]},
  "tags_update": {"add":["객잔야간"],"remove":["대로이동"]},
  "location": "산서 동주 객잔 2층",
  "time_advance_minutes": 30
}
```
- DB 트랜잭션 내 적용. 충돌(예: HP < 0)은 도메인 룰로 클램프.

### 5-6. Step E (부수) — Summary (주기적)
- N턴(기본 20)마다 Flash/Haiku로 `ProgressSummary` 생성.
- 이후 턴의 Writer/Planner 입력에 요약만 포함(원문 장면은 참조 id로).

### 5-7. 프롬프트 파일 명세
- `prompts/planner.j2` — 시스템: Constitution + "너는 장면 설계자다" + JSON 스키마.
- `prompts/writer.j2` — 시스템: Constitution + 출력 형식 강제 + 선택 모듈 삽입.
- `prompts/state_updater.j2` — 순수 구조화. 창작 금지.
- `prompts/summarizer.j2` — 과거 N턴 요약.
- `prompts/partials/status_box.j2` — 상태창 템플릿(오차 검증용).

---

## 6. Retrieval 로직 설계

### 6-1. 태그 추출 (`retrieval/tag_extractor.py`)
- 입력: 현재 상태(자원·경지·체질·상태이상·세력명성·위치·계절·시간) + 직전 Scene 이벤트 태그 + 유저 입력.
- 규칙 기반 추출(정규식/매핑표) + 간이 룰(예: 기력 <25% → `기력고갈`, 절정 문턱 조건 충족 → `절정문턱`).
- 최종 `state_tags = {event_tags, condition_tags, relation_tags, faction_tags, scene_tags, time_tags, martial_tags}`.

### 6-2. 모듈 인덱싱 (`retrieval/loader.py`)
- 부팅 시 `RuleModule`/`DictionaryModule`의 `tags_json`, `aliases_json`, `content`를 메모리 로드.
- 보조 인덱스: 태그→모듈 id 리스트, alias→태그 매핑, 모듈별 BM25 문서(content).

### 6-3. 스코어링 (`retrieval/scorer.py`)
```
score(module) =
    α * count(exact_match(tag, module.tags))
  + β * count(alias_match(tag, module.aliases))
  + γ * bm25(user_input + state_summary, module.content)
  + δ * module.priority
  - ε * penalty(광역태그 비율)
```
- 기본 가중치: α=3.0, β=1.5, γ=1.0, δ=0.5, ε=2.0 (config로 조정).
- 광역 태그(`전투`,`무공`,`정파`,`사파`) 감점.
- **반드시 포함** 되어야 하는 "상시 규칙"(예: `rule_combat_judgment`가 전투 태그 1개라도 있으면 우선)은 priority로 처리.

### 6-4. 선택
- Top-K(기본 5) 선택, 최대 10까지 config.
- Rule과 Dict 비율 강제: Rule 최소 2개 / Dict 최소 2개(가능할 때).
- `RetrievalLog`에 후보·점수·선택·이유 저장.

### 6-5. Phase 2 확장
- 로컬 임베딩(`sentence-transformers/multilingual-e5`) 인덱스 추가.
- 하이브리드(BM25 + 코사인) 결합 검색.

### 6-6. 동적 갱신
- 관리자가 모듈 CRUD 시 인메모리 인덱스 재빌드(파일 감시 없이 API 호출 시 invalidate).

---

## 7. 구현 우선순위 (Phase 별 순서)

### Phase 1 — MVP (승인 직후 착수)
**순서 엄수**:
1. 프로젝트 스캐폴드(pyproject, FastAPI hello, vite 초기화, alembic 초기화).
2. 설정 시스템(`.env`, `settings.py`, `config/app.yaml`).
3. DB 모델 전체 선언 + 최초 Alembic migration.
4. 시드 로더(세력·NPC·무공·아이템·Rule·Dict·퀘스트·지명·Constitution).
5. LLM 어댑터(google → anthropic → openai 순) + router + schemas.
6. Prompt 템플릿 4종(planner/writer/state/summarizer) + partials.
7. Retrieval 엔진 Phase 1(태그+alias+BM25).
8. Turn Orchestrator 4단계 파이프라인 + output_validator(상태창 재시도 포함).
9. Character 생성(자동 보정) + Session 생성.
10. 세이브/로드(자동 슬롯 3 + 수동) + 롤백.
11. REST API 전체(§4) + SSE(선택).
12. React SPA 최소 UI(채팅/상태창/캐릭터 생성/세이브).
13. 기본 관리자 UI(Constitution/RuleModule/DictModule/NPC).
14. 유닛 테스트(도메인 규칙·리트리벌·파서) + 통합 테스트(턴 1회).
15. 로컬 실행 스크립트(`scripts/run_dev.sh`) + README.

### Phase 2 — 안정화
1. Writer 잘림 감지·재시도 고도화(상태창 단독 재생성).
2. NPC 일관성 검증기(speech_examples 대비 말투 일치도 스코어링).
3. 상태이상 18종 완전 구현(이벤트 트리거·치유 경로).
4. 인과 시스템(생성·우선순위·발동·만료) + 퀘스트 연동.
5. Retrieval 로그 UI(관리자 탭).
6. 금지어 필터 강화(서버 후처리).
7. 통합 E2E 시나리오 테스트 5종.

### Phase 3 — 고도화
1. 주기적 장기 기억 요약(`ProgressSummary`).
2. 중요 이벤트 자동 추출·기록.
3. 퀘스트 체계 완성(등급별 분기·실패 패널티).
4. 관리자 UI 완성(Prompt 템플릿 에디터, LLM 설정 UI, 테스트 플레이 모드).
5. 임베딩 기반 semantic 검색 추가(하이브리드).
6. 모듈 추천 시스템(자주 함께 로드된 모듈 클러스터링).
7. 성능 튜닝(토큰·지연·DB 인덱스).

---

## 8. 위험 요소 및 트레이드오프

| # | 위험/결정 | 선택 | 대안 | 트레이드오프 |
|---|---|---|---|---|
| T1 | 상태창 잘림 | 예산 강제 + 2회 재시도 + 단독 재생성 | 단일 호출 믿기 | 비용·지연 증가 ↔ 몰입 안정 |
| T2 | 체력/내공 vs HP/KI | DB 컬럼 완전 분리 | 하나로 공용 | 스키마 복잡 ↔ 치명 오류 방지 |
| T3 | Retrieval 엔진 | Phase1 키워드+BM25, Phase2 하이브리드 | 처음부터 임베딩 | 초기 단순 ↔ 초기 품질 일부 손해 |
| T4 | 동기/비동기 | async 전면 | 전부 sync | 복잡 ↔ LLM IO 병목 완화 |
| T5 | UI 형태 | FastAPI+React | CLI/TUI | 개발량 ↔ 상태창 시각화 품질 |
| T6 | LLM JSON 강제 실패 | 파서 보정 + 1회 재시도 | 실패 시 중단 | 지연 ↔ 견고성 |
| T7 | SQLite 동시성 | 단일 작성자 전제 + WAL | 다중 DB | 제약 ↔ 단순성 |
| T8 | 공급자 스위칭 | 환경변수 + 어댑터 | 코드 분기 | 추상화 비용 ↔ 교체 용이 |
| T9 | 롤백 정책 | Scene 단위 DB 스냅샷 | 턴 이벤트 재실행 | 디스크 사용 ↔ 단순/안전 |
| T10 | 저작권 금지어 | 블랙리스트 후처리 | LLM 지시만 | 오탐 ↔ 유출 방지 |
| T11 | NPC locked 편집 | 관리자만, 명시적 해제 | 자유 수정 | UX 번거로움 ↔ 일관성 |
| T12 | 시드 데이터 볼륨 | APPENDIX 최소치 + 추후 확장 | 대량 선투입 | 빈약 ↔ 빠른 MVP |
| T13 | 테스트 비용 | Mock LLM + 계약 테스트 | 실제 호출 | 충실도 ↔ 비용/시간 |
| T14 | 자동 세이브 빈도 | 매 턴 | N턴 | 디스크 ↔ 안전 |

### 8-1. 미해결/합리적 기본값으로 고정(결정 사항)
- 언어/프레임워크: Python 3.11 + FastAPI + SQLAlchemy(async) + Alembic + Jinja2.
- 프론트: React+Vite SPA.
- 기본 LLM: Google Gemini(2.5 Pro / 2.0 Flash).
- 프로젝트 이름: `wuxia-engine` (가칭).
- 라이선스: 비공개 로컬 프로젝트.

---

## 9. 수정/생성될 파일 전체 목록

### 9-1. 생성(신규) — 루트·설정
- `README.md`
- `pyproject.toml`
- `alembic.ini`
- `.env.example`
- `.gitignore`
- `config/app.yaml`
- `config/logging.yaml`
- `config/constants.yaml`

### 9-2. 생성 — 시드
- `seed/constitution.md`
- `seed/factions.yaml`
- `seed/npcs/*.yaml` (최소 10)
- `seed/martial_arts/*.yaml` (최소 30)
- `seed/items/*.yaml` (최소 20)
- `seed/rule_modules/*.yaml` (최소 10: breakthrough_tier, combat_judgment, status_effect, martial_acquisition, relationship_change, cause_effect, ki_exhaust, death_handling, faction_reputation, breakthrough_madness)
- `seed/dict_modules/dict_appearance.yaml`
- `seed/dict_modules/dict_personality.yaml`
- `seed/dict_modules/dict_speech_style.yaml`
- `seed/dict_modules/dict_martial_names.yaml`
- `seed/quests/*.yaml` (최소 5)
- `seed/locations.yaml` (최소 10)

### 9-3. 생성 — 프롬프트
- `prompts/planner.j2`
- `prompts/writer.j2`
- `prompts/state_updater.j2`
- `prompts/summarizer.j2`
- `prompts/partials/npc_skeleton.j2`
- `prompts/partials/status_box.j2`
- `prompts/partials/output_budget.j2`

### 9-4. 생성 — 백엔드 소스
- `src/wuxia_engine/__init__.py`
- `src/wuxia_engine/main.py`
- `src/wuxia_engine/settings.py`
- `src/wuxia_engine/api/deps.py`
- `src/wuxia_engine/api/routes_session.py`
- `src/wuxia_engine/api/routes_character.py`
- `src/wuxia_engine/api/routes_turn.py`
- `src/wuxia_engine/api/routes_save.py`
- `src/wuxia_engine/api/routes_info.py`
- `src/wuxia_engine/api/routes_admin.py`
- `src/wuxia_engine/services/character_creation.py`
- `src/wuxia_engine/services/turn_orchestrator.py`
- `src/wuxia_engine/services/save_load.py`
- `src/wuxia_engine/services/info_query.py`
- `src/wuxia_engine/services/admin.py`
- `src/wuxia_engine/domain/character.py`
- `src/wuxia_engine/domain/cultivation.py`
- `src/wuxia_engine/domain/combat.py`
- `src/wuxia_engine/domain/status_effects.py`
- `src/wuxia_engine/domain/relationships.py`
- `src/wuxia_engine/domain/cause_effect.py`
- `src/wuxia_engine/domain/reputation.py`
- `src/wuxia_engine/domain/economy.py`
- `src/wuxia_engine/domain/time_weather.py`
- `src/wuxia_engine/domain/martial_arts.py`
- `src/wuxia_engine/pipeline/orchestrator.py`
- `src/wuxia_engine/pipeline/planner.py`
- `src/wuxia_engine/pipeline/writer.py`
- `src/wuxia_engine/pipeline/state_updater.py`
- `src/wuxia_engine/pipeline/output_validator.py`
- `src/wuxia_engine/retrieval/engine.py`
- `src/wuxia_engine/retrieval/tag_extractor.py`
- `src/wuxia_engine/retrieval/scorer.py`
- `src/wuxia_engine/retrieval/loader.py`
- `src/wuxia_engine/prompts/builder.py`
- `src/wuxia_engine/prompts/jinja_env.py`
- `src/wuxia_engine/prompts/parsers.py`
- `src/wuxia_engine/llm/base.py`
- `src/wuxia_engine/llm/google.py`
- `src/wuxia_engine/llm/anthropic.py`
- `src/wuxia_engine/llm/openai.py`
- `src/wuxia_engine/llm/router.py`
- `src/wuxia_engine/llm/schemas.py`
- `src/wuxia_engine/db/base.py`
- `src/wuxia_engine/db/session.py`
- `src/wuxia_engine/db/models/__init__.py`
- `src/wuxia_engine/db/models/character.py`
- `src/wuxia_engine/db/models/npc.py`
- `src/wuxia_engine/db/models/faction.py`
- `src/wuxia_engine/db/models/martial_art.py`
- `src/wuxia_engine/db/models/learned_art.py`
- `src/wuxia_engine/db/models/status_effect.py`
- `src/wuxia_engine/db/models/relationship.py`
- `src/wuxia_engine/db/models/faction_reputation.py`
- `src/wuxia_engine/db/models/cause_effect.py`
- `src/wuxia_engine/db/models/inventory.py`
- `src/wuxia_engine/db/models/quest.py`
- `src/wuxia_engine/db/models/story_session.py`
- `src/wuxia_engine/db/models/scene.py`
- `src/wuxia_engine/db/models/breakthrough.py`
- `src/wuxia_engine/db/models/progress_summary.py`
- `src/wuxia_engine/db/models/prompt_templates.py`
- `src/wuxia_engine/db/models/rule_module.py`
- `src/wuxia_engine/db/models/dict_module.py`
- `src/wuxia_engine/db/models/logs.py`
- `src/wuxia_engine/db/repositories/character_repo.py`
- `src/wuxia_engine/db/repositories/npc_repo.py`
- `src/wuxia_engine/db/repositories/scene_repo.py`
- `src/wuxia_engine/db/repositories/module_repo.py`
- `src/wuxia_engine/db/repositories/log_repo.py`
- `src/wuxia_engine/seeders/__init__.py`
- `src/wuxia_engine/seeders/load_factions.py`
- `src/wuxia_engine/seeders/load_npcs.py`
- `src/wuxia_engine/seeders/load_martial_arts.py`
- `src/wuxia_engine/seeders/load_items.py`
- `src/wuxia_engine/seeders/load_rule_modules.py`
- `src/wuxia_engine/seeders/load_dict_modules.py`
- `src/wuxia_engine/seeders/load_quests.py`
- `src/wuxia_engine/seeders/load_locations.py`
- `src/wuxia_engine/utils/logging.py`
- `src/wuxia_engine/utils/rng.py`
- `src/wuxia_engine/utils/forbidden_words.py`
- `src/wuxia_engine/utils/text.py`
- `src/wuxia_engine/schemas/character.py`
- `src/wuxia_engine/schemas/turn.py`
- `src/wuxia_engine/schemas/save.py`
- `src/wuxia_engine/schemas/admin.py`
- `src/wuxia_engine/schemas/info.py`

### 9-5. 생성 — 마이그레이션
- `migrations/env.py`
- `migrations/versions/0001_initial.py`

### 9-6. 생성 — 프론트엔드
- `web/index.html`
- `web/vite.config.ts`
- `web/package.json`
- `web/tsconfig.json`
- `web/src/main.tsx`
- `web/src/App.tsx`
- `web/src/api/client.ts`
- `web/src/components/ChatView.tsx`
- `web/src/components/StatusPanel.tsx`
- `web/src/components/CharacterCreationForm.tsx`
- `web/src/components/SaveSlotManager.tsx`
- `web/src/components/AdminPanel/ConstitutionEditor.tsx`
- `web/src/components/AdminPanel/RuleModuleEditor.tsx`
- `web/src/components/AdminPanel/DictModuleEditor.tsx`
- `web/src/components/AdminPanel/NPCEditor.tsx`
- `web/src/components/AdminPanel/MartialArtEditor.tsx`
- `web/src/components/AdminPanel/DebugTools.tsx`
- `web/src/styles/*.css`

### 9-7. 생성 — 스크립트·테스트
- `scripts/init_db.py`
- `scripts/seed_all.py`
- `scripts/run_dev.sh`
- `scripts/export_session.py`
- `tests/unit/test_cultivation.py`
- `tests/unit/test_combat.py`
- `tests/unit/test_status_effects.py`
- `tests/unit/test_retrieval.py`
- `tests/unit/test_prompt_parser.py`
- `tests/unit/test_llm_router.py`
- `tests/unit/test_character_autocorrect.py`
- `tests/integration/test_turn_pipeline.py`
- `tests/integration/test_save_load.py`
- `tests/fixtures/*.yaml`

### 9-8. 수정(기존) — 해당 없음
- 본 프로젝트는 신규. 수정 대상 기존 파일 없음.
- 예외: 레포에 이미 존재하는 파일(있다면) — `.gitignore`, `README.md`는 덮어쓰기 대신 병합 편집.

### 9-9. 미생성 의도(현 단계 금지)
- 실제 소스 코드 본문
- `data/` 하위 런타임 파일
- 패키지 설치 산출물(`uv.lock`, `node_modules`)
- Alembic 실제 마이그레이션 리비전 내용
- 프롬프트 실제 본문(템플릿 파일만 열거)

---

## 10. 정의된 완료 기준 (Phase 1 MVP DoD)
- [ ] `POST /characters`로 배경 13종 전부 자동 보정 통과.
- [ ] `POST /turns` 1회 수행 시 Writer 출력에 상태창 100% 포함(잘림 시 재시도로 복구).
- [ ] Retrieval Top-5 선택 로그가 `RetrievalLog`에 저장.
- [ ] LLM_PROVIDER를 google↔anthropic↔openai로 재시작 없이 또는 재시작만으로 스위칭 성공.
- [ ] 자동 세이브 3슬롯 순환 + 수동 세이브·로드 성공.
- [ ] 유닛 테스트 주요 룰 6종 통과.
- [ ] E2E: 캐릭터 생성 → 10턴 진행 → 세이브 → 롤백 → 재개 성공.

---

## 11. 다음 단계
- **본 문서 승인** 시 Phase 1 MVP §7 순서대로 착수.
- 승인 전: 코드·파일·패키지·실행·마이그레이션 일체 금지.
