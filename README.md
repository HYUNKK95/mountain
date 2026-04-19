# 정통 무협 스토리 엔진 (Wuxia Story Engine)

단일 사용자용 로컬 무협 텍스트 어드벤처. FastAPI + SQLite + LLM 4단계 파이프라인
+ React SPA. `MASTER_PROMPT_v3_FINAL.md` · `research.md` · `plan.md` 를 SSOT로 한다.

## 구조

- `src/wuxia_engine/` — 백엔드 (FastAPI, SQLAlchemy async, Alembic)
  - `api/` REST 라우트
  - `services/` 비즈니스 로직(캐릭터/세션/턴/세이브/상태/리트리벌)
  - `llm/` 공급자 어댑터(stub/google/anthropic/openai) + router
  - `prompts/` Jinja2 템플릿 로더 + 파서
  - `retrieval/` 태그/BM25/스코어링 (plan.md §6-3)
  - `db/models/` ORM 모델 (plan.md §3-2)
  - `seed/loader.py` 초기 데이터 로더
- `prompts/` Jinja2 프롬프트 템플릿(planner/writer/state_updater/summarizer)
- `seed/` 세력·NPC·무공·아이템·규칙·사전·지명·Constitution 시드
- `config/` 런타임 상수 YAML
- `migrations/` Alembic
- `web/` React + Vite SPA (채팅/상태창/캐릭터 생성)
- `scripts/run_dev.sh` 로컬 실행 스크립트
- `tests/` 유닛·통합 테스트

## 빠른 실행

```bash
python -m pip install -e ".[dev]"
cp .env.example .env          # LLM_OFFLINE_STUB=1 기본
./scripts/run_dev.sh seed     # 시드 적재
./scripts/run_dev.sh backend  # uvicorn 127.0.0.1:8000
# 다른 탭에서
cd web && npm install && npm run dev   # http://127.0.0.1:5173
```

## 4단계 파이프라인

1. **Retrieval** — 상태 요약·사용자 입력에서 태그 추출 → RuleModule/DictionaryModule/NPC
   후보 수집 → `α·정확태그 + β·별칭 + γ·BM25 + δ·우선순위 - ε·광역태그페널티`
   식으로 Top-K 선택 (`retrieval_*` 설정으로 튜닝).
2. **Planner** — 4층 프롬프트(Constitution + 선택 모듈 + 상태요약 + 입력)로 장면 설계
   JSON을 생성.
3. **Writer** — Planner 계획 + NPC 골격을 받아 한국어 서술 + 상태창을 출력.
   상태창 필수 섹션이 빠지면 최대 2회 재생성, 여전히 실패 시 상태창 단독 폴백.
4. **State Updater** — Writer 출력과 Planner 의도를 기반으로 자원·관계·인과·명성·
   상태이상·위치·시간을 DB에 반영.

모든 단계는 stub LLM으로 결정적 실행 가능하다(`LLM_OFFLINE_STUB=1`).

## API (발췌)

| 메서드 | 경로 | 설명 |
|---|---|---|
| POST | `/api/v1/sessions` | 세션 생성 |
| POST | `/api/v1/characters` | 캐릭터 생성(자동 보정 포함) |
| POST | `/api/v1/turns` | 한 턴 진행 |
| GET  | `/api/v1/turns/{id}` | 턴 상세 |
| POST | `/api/v1/saves/manual` | 수동 세이브 |
| POST | `/api/v1/saves/load` | 로드 |
| POST | `/api/v1/saves/rollback` | 특정 턴으로 롤백 |
| GET  | `/api/v1/info/{cid}/...` | NPC/인과/명성/무공/소지품/상태이상 조회 |
| CRUD | `/api/v1/admin/*` | 헌법·Rule·Dict·NPC 관리 (헤더 `X-Admin: 1`) |

## 테스트

```bash
python -m pytest
```

## 설계 원칙(요약)

- 성장 스탯(체력/내공)과 현재 자원(HP/Ki/MP/피로)은 **컬럼 단위로 분리**된다.
- 상태창은 **불가침** — 서술/대사보다 우선해 출력된다(재시도 + 폴백).
- LLM 공급자 전환은 `LLM_PROVIDER` 환경변수 하나로만 수행된다.
- 4층 프롬프트(Constitution + Rule + Dict + Runtime)와 4단계 파이프라인은 원칙적으로
  생략되지 않는다.
- 기존 작품의 고유 인물·세력·초식명 사용을 금지한다.

자세한 사양은 `plan.md`, `MASTER_PROMPT_v3_FINAL.md`를 참조하라.
