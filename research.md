# research.md
## 정통 무협 인터랙티브 스토리 엔진 — 요구사항 분석

> 단일 진실원본(SSOT): `MASTER_PROMPT_v3_FINAL.md`
> 본 문서는 해당 프롬프트의 전 섹션을 정독 후 도출한 분석 결과.
> 구현 지침이 아니라 **요구사항 해석**과 **기술 전제 확정**이 목적.

---

## 1. 프로젝트 개요

### 1-1. 정체성
- **무엇**: 정통 무협 군상극 텍스트 RPG 엔진.
- **누가**: 1인 로컬 플레이 전용(개발자 본인 단독 사용).
- **어디서**: 로컬 실행. 클라우드 배포 없음.
- **왜**:
  1. 바이브코딩 발전 확인
  2. 저비용으로 고품질 플레이
  3. 몰입 가능한 세계관 생성
  4. 로컬 DB(SQLite)로 안정성 확보
  5. 게임 진행 중 스토리·인물 일관성 유지
  6. 자유도 극대화
- **성능 방향**: "타협 없음". 1인 전용이므로 복잡·무거운 구조 허용.

### 1-2. 독창성 제약
- 화산귀환 등 특정 작품의 고유 인물명·세력명·비급명 **사용 금지**.
- 장르 공유재(태극/금강/매화/자하/혈도/경혈 등)는 자유 사용.
- 프롬프트 내 이미 독창 세력(천검문, 남궁세가, 혈천교 등) 16개 + 배경 기반 설정 확정.

---

## 2. 기능 요구사항 전수 목록

### 2-1. 세계관·설정
- 중원 무림 혼란기. 정사 경계 붕괴.
- 세력 분류: 구대문파(9), 오대세가(5), 무림연맹, 마도(2), 사도오패(5), 새외무림(3), 중립(3) → **총 27 엔티티 이상**이 시드로 필요. (프롬프트 표기상 "16개 세력"은 대분류 카운트. 실제 개별 세력은 더 많음 — 시드 최소치는 APPENDIX 기준으로 16 대분류 커버면 충분하다고 해석.)
- 세력 간 초기 관계값(±100) 정의됨.

### 2-2. 캐릭터 시스템
- **입력**: 이름/나이/성별/배경/(선택) 추가 설정.
- **배경표**: 13종 (내문/속가/제명, 세가 적통/방계/서출, 표국/낭인/개방, 사도/마교, 멸문/폐공/새외).
- **자동 보정**: 장문인·완성형·희귀혈통·과도 중첩 모두 규격에 맞춰 자동 다운스케일, 투명 안내.
- **체질 12종**: 순양/순음/철골/혜근/공명/독/무맥/천살/음양/천마/불사 등.
- **성장 스탯(1~1000)**: 근골·오성·신법·체력·내공·매력·기연 (7개).
- **현재 자원**: 생명력(HP), 기력(KI), 정신력(MP), 피로도(FT).
- **핵심 분리 원칙**: 성장스탯 체력/내공 ≠ 현재자원 생명력/기력.
  - 최대 생명력 = 체력스탯 × 경지계수 + 체질/영약 보정.
  - 최대 기력   = 내공스탯 × 경지계수 + 심법/영약 보정.
- **경지 8단계**: 범인 → 삼류 → 이류 → 일류 → 절정 → 초절정 → 화경 → 현경.
  - 독립 스탯 아님. AND 조건 충족 시 돌파 판정.
- **보조 수치**: 전투력 지수, 내공 밀도, 자연 회복력, 기민도, 위압도.

### 2-3. 무공 시스템
- 스키마 명시됨(JSON): id/name/category/grade/faction/attribute/proficiency/requirements/ki_cost/effects/mastery_bonuses.
- **분류 13종**: 내공심법·검/도/장/지/권법·신법·암기·독공·진법·점혈·기공·심법·기타.
- **등급 6**: 하품/중품/상품/상승/절학/신공.
- **숙련도 6단**: 입문/소성/대성/정통/화경/자득.
- **습득 경로 5**: 정규/비급/기연/구전/전투체득.
- 체질 불호환·상품 이상 무근거 습득은 금지 (주화입마 위험).

### 2-4. 전투 시스템
- 공격/방어 판정값 = 전투력지수 × 무공숙련도 × 상황 × 기연변수(±15%).
- 결과 6단계 (완승~압도적 패배).
- 행동 유형 12종 (일반/무공/전력/방어/회피/점혈/위압/독·암기/진법/도주/항복/협상).
- 지속 패널티 표(기력/생명력/정신력/피로도 구간별).
- 경지 차 표(0~3+).
- 다인 전투·진법·관전 학습 규칙.
- 사망 처리: 자동 세이브 복귀 or 완전 소멸(뉴게임) + 묘비 기록.

### 2-5. 상태이상
- 스키마 명시. 18종 나열(독상/내상/출혈/마비/골절/쇠약/혼미/냉기중독/화상/주화입마조짐/주화입마/기해손상/폐공징조/심마/기갈/점혈봉쇄/전율/마기오염).
- 단계·효과·악화/치유 조건·치명조건 규격화됨.

### 2-6. 인연·관계
- NPC 관계 스키마(관계값, 감정라벨, 관계유형, 신뢰깊이, shared_secrets, shared_events, hidden_flag, debt, last_known_location).
- 관계 수치 10구간(-100~+100).
- 기본 ±15/턴, 예외(±30) 트리거 명시.
- 세력 명성 구간(-100~+100) 정의.

### 2-7. NPC 일관성
- locked 필드로 고정 속성 불변 보호.
- 고정: 외모/성격/말투/무공/세력 내 위치/speech_examples.
- 가변: 관계값/감정/위치/부상/비밀 공개.
- **원칙**: NPC 전체 데이터를 프롬프트에 매 턴 주입 금지. DB 엔티티로 관리, 필요 시 id + 골격만 주입.

### 2-8. 게임성 확장
- 인과(은/원/업/연/채) 이벤트 시스템 — trigger_condition, potential_event, used.
- 강호 명성(0~1000, 7구간).
- 경제(문/냥/관/금, 1금=10만문).
- 시간·계절(1턴=15분~수시간, 계절별 효과).
- 피로 & 회복 규칙표.
- 탐색·정보 등급 4종.
- 수련 방식 6종 + 성장 공식.
- 소지품·장비(무기/방어구/장신구2/특수).
- 퀘스트 등급 4종.

### 2-9. 프롬프트 파이프라인 (핵심 아키텍처)
- **4층 구조**: Constitution / Rule Modules / Dictionary Modules / Runtime State.
- **4단계 LLM 파이프라인**:
  - A. Retrieval (태그 기반 모듈 최대 5개 선택).
  - B. Planner (Gemini 2.5 Pro 등) → 장면 계획 JSON(output_budget 포함).
  - C. Writer (동급 모델) → 서술 + 상태창. 예산 초과 시 묘사 축약 → 상태창 우선.
  - D. State Updater (경량 모델) → 자원/관계/상태이상/인과/명성/태그 갱신 후 SQLite 저장.
- **잘림 방지**: 상태창 누락 감지 → 자동 재시도(최대 2회) → 실패 시 최소 상태창 단독 출력.

### 2-10. LLM 공급자
- 환경변수 스위칭(google/anthropic/openai), 코드 수정 없음.
- 기본: Google Gemini (2.5 Pro Planner/Writer, 2.0 Flash State/Summary).
- 대안: Anthropic(sonnet-4-6/haiku-4-5), OpenAI(gpt-4o/gpt-4o-mini).

### 2-11. Retrieval 엔진
- state_tags 7종 카테고리(event/condition/relation/faction/scene/time/martial).
- 검색 우선순위: exact → alias → semantic. 광역 태그 감점.
- 기본 5개 동시 로드(config 1~10 조절).
- Retrieval 로그 저장: "이 모듈이 선택된 이유" 추적.
- Rule/Dictionary 모듈 예시 목록 명시.

### 2-12. 출력 형식
- 고정 헤더: `📆 [연호] | 월·일 | 시각 | 날씨 | 위치 | ☞ 강호 소문`.
- 장면 서술 ≤ 8문장 + 핵심 대사 1회.
- 반드시 `【 상태창 】` 블록을 매 턴 말미에 출력.
- 상태창 필드: 기본정보/현재자원/성장스탯/상태&무공/소지&경제/현재대상(전투시)/주요인연.

### 2-13. 데이터 모델(Entity 총람)
- Core: UserCharacter, NPC, Faction, MartialArt, LearnedArt, Technique.
- State: StatusEffect, Relationship, FactionReputation, CauseEffect, InventoryItem, ActiveQuest.
- Session: StorySession, Scene, BreakthroughAttempt, ProgressSummary.
- Prompt: ConstitutionRule, RuleModule, DictionaryModule, PromptTemplate.
- Log: RetrievalLog, StateChangeLog, RelationChangeLog, CauseEffectLog.

### 2-14. 관리자 기능
- 프롬프트 CRUD, 세계관 CRUD, LLM 설정, 세션 관리(세이브/리셋/export/롤백), 디버그(Retrieval 로그 등).

### 2-15. 사용자 기능
- 캐릭터 생성, 자유 텍스트 행동 입력, 상태창 조회, N턴 로그 조회.
- 자동 세이브(매 턴) + 수동 세이브(무제한) + 롤백.
- 정보 조회(NPC/인과/명성/세력/무공/소지품/상태이상).

### 2-16. 구현 Phase (프롬프트 제공)
- **Phase 1 MVP**: 캐릭터 생성+자동 보정 / 세션·세이브·로드 / 4단계 파이프라인 / 상태창 잘림 방지 / Rule·Dict 검색 / 3사 스위칭.
- **Phase 2 안정화**: 잘림 감지 자동 재시도 / NPC 일관성 검증 / 상태이상 전체 / 인과 시스템 / Retrieval 로그 UI.
- **Phase 3 고도화**: 장기 기억 자동 요약 / 중요 이벤트 자동 기록 / 퀘스트 / 관리자 UI 완성 / 모듈 추천.

### 2-17. 시드 데이터 요구 (APPENDIX)
- 세력 16, NPC ≥10, 무공 ≥30, 아이템 ≥20, Rule ≥10, Dict 4분류 각 1, 퀘스트 5, 지명 10, Constitution 1.

---

## 3. 제약·금지 요구 (SECTION 17)
- 기존 작품 고유 명칭 사용 금지.
- 모놀리식 프롬프트 금지.
- 체력/내공 ↔ 생명력/기력 혼용 금지(**핵심 설계 오류 방지**).
- 상태창 생략 금지.
- 광역 태그 남발 금지.
- NPC 전체 데이터 매 턴 주입 금지.
- 조건 없이 상품 이상 무공 습득 금지.
- 단일 LLM 호출로 전체 처리 금지 → 4단계 강제.
- 경지 차 무시 전투 결과 금지.
- 주인공 중심 세계 운영 금지.
- 클라우드 DB 의존 금지.
- **승인 없는 구현 시작 금지**.

---

## 4. 유사 시스템 분석 (크랙 등 기존 사례 비교)

| 선행 사례 | 특징 | 본 프로젝트와의 차이 |
|---|---|---|
| AI Dungeon | 자유도 높음 | 일관성·세계관 관리 부재 |
| 크랙(Crack) 류 TRPG GPT 프론트엔드 | 세계관 프롬프트 + 상태창 | 4단계 파이프라인·Retrieval·장기 기억 부재 |
| Ren'Py / Twine | 선택지 기반 분기 | LLM 자유입력·상태 추적 부재 |
| SillyTavern | 캐릭터 카드·Lorebook | Retrieval 태그 기반 자동 모듈화 부분적, DB·파이프라인 없음 |
| LangChain Agent + RAG | Retrieval 우수 | 게임 상태 추적·출력 예산·상태창 잘림 방지 도메인 특화 부재 |

**시사점**:
- SillyTavern의 Lorebook 개념이 Rule/Dictionary Module과 가장 유사 → 태그 기반 검색 패턴 벤치마크.
- LangChain/LlamaIndex의 Retriever 추상 재사용 가능하나, **의존 최소화**를 위해 자체 경량 구현 권장.
- 상태창 잘림 문제는 OpenAI/Anthropic 모두에 공통으로 발생 → **토큰 예산 명시 + 후처리 검증 + 재시도**가 유일한 안정책.

---

## 5. 기술 스택 검토

### 5-1. 기본 전제
- 로컬 실행, 1인 사용 → 단일 프로세스·단일 머신 가정 가능.
- 로컬 DB 강제: **SQLite**(표준 라이브러리). 외부 DB 금지.
- 코드 도구: Claude Code 또는 Devin → Python 3.11+ 우선 가정(LLM SDK 호환성 최상).

### 5-2. 후보 스택 비교

| 축 | 옵션 A (권장) | 옵션 B | 옵션 C |
|---|---|---|---|
| 언어 | Python 3.11+ | TypeScript | Rust |
| 서버 | FastAPI + Uvicorn | Node + Fastify | Actix |
| DB 드라이버 | SQLAlchemy 2.x + sqlite3 | Prisma | rusqlite |
| LLM SDK | `google-genai`, `anthropic`, `openai` | 공식 JS SDK | reqwest 수동 |
| 프론트 | React+Vite (또는 CLI 텍스트 UI) | Next.js | Dioxus |
| 프롬프트 템플릿 | Jinja2 | Handlebars | askama |
| 작업 큐 | 없음(동기) / asyncio | BullMQ | tokio |
| 임베딩 | (선택) sentence-transformers / google embeddings | OpenAI embeddings | — |

**권장**: **옵션 A (Python + FastAPI + SQLAlchemy + React/Vite 또는 간단한 CLI/TUI)**.
이유:
- 3사 LLM SDK 성숙도 최고.
- SQLite/SQLAlchemy로 엔티티 다수(≥25) 관리 용이.
- 1인 개발·실험 속도 최고.
- 프론트는 1인 플레이 기준으로 **React SPA** 또는 **CLI/TUI(Textual 등)** 중 후자가 경량. 다만 상태창 배지·진행바 시각화는 웹 UI가 유리 → **FastAPI + React 단일 페이지**를 기본안으로.

### 5-3. LLM 추상화
- 공급자 전환 환경변수 1개(`LLM_PROVIDER`) + 모델명 4개(PLANNER/WRITER/STATE/SUMMARY).
- 내부에서 공통 인터페이스 `LLMClient.generate(system, messages, max_tokens, json_mode)`로 통일.
- 각 공급자 어댑터는 얇게 유지(차이점은 json_mode, safety setting, stop seq 정도).

### 5-4. Retrieval 구현 옵션
- 최소: **태그 정확일치 + alias + BM25/키워드 스코어링**(Whoosh 또는 자체 TF-IDF).
- 확장: 로컬 임베딩(sentence-transformers) → FAISS/Chroma 벡터 인덱스.
- Phase 1은 **태그+alias+간이 BM25**만으로 충분. semantic은 Phase 2 이후.

### 5-5. 프롬프트 템플릿
- Jinja2 + YAML 프런트매터.
- 버전 관리: `PromptTemplate` 엔티티에 저장, 파일로도 백업.

---

## 6. 주요 위험 요소 분석

| # | 위험 | 영향 | 완화책 |
|---|---|---|---|
| R1 | 상태창 잘림(핵심 UX 파괴) | 고 | output_budget 강제 + 후처리 검증 + 2회 재시도 + 최소 상태창 단독 재생성 |
| R2 | 체력/내공 vs 생명력/기력 혼동 | 고 | 스키마 완전 분리, ORM 필드명도 분리, 검증 유닛테스트 |
| R3 | NPC 인격 붕괴(말투·성격 표류) | 고 | locked 필드 + speech_examples 항시 참조, 변경은 서사 근거 기록 필수 |
| R4 | Retrieval 품질 저하(광역 태그 남발) | 중 | 광역 태그 감점, 로그로 피드백, 태그 사전 정비 |
| R5 | 컨텍스트 폭발(프롬프트 비대) | 고 | 4층 분리, 최대 5개 모듈, NPC id+골격만 주입 |
| R6 | 경지 차 무시된 결과 | 중 | rule_breakthrough_tier·rule_combat_judgment 상시 로드 대상으로 태깅 |
| R7 | LLM 공급자별 응답 형식 차이(JSON mode 등) | 중 | 어댑터 레이어 + 출력 파서 재시도 |
| R8 | 장기 플레이 시 DB 비대·느려짐 | 저 | 로그 테이블 파티셔닝(월별)·요약으로 원본 압축 |
| R9 | 저작권 위반 토큰 유출(기존 작품 명칭) | 고 | 금지어 필터(서버측) + Constitution 강제 + 응답 후처리 교체 |
| R10 | 무한 루프·API 비용 폭증 | 중 | 재시도 상한, 턴당 호출 수 제한, 토큰 한도 config |
| R11 | 주화입마/사망 판정의 재현성 | 중 | RNG seed 저장, 판정 로그 persist |
| R12 | 세이브 슬롯 롤백 시 인과 일관성 깨짐 | 중 | Scene 단위 스냅샷 + CauseEffect 참조 무결성 검증 |
| R13 | 자유입력 악의적 탈옥 시도 | 저 | Constitution 우선순위 고정, 시스템 프롬프트 하단 반영 |
| R14 | 1인 개발 일정 리스크 | 중 | Phase 1 최소 기능부터, Phase 2/3는 점진 |

---

## 7. LLM 파이프라인 선행 조사

### 7-1. Gemini 2.5 Pro
- 긴 컨텍스트(1M 토큰) 장점. JSON 모드 지원.
- Planner/Writer로 적합. Flash는 State/Summary에 적합.
- 구조화 출력: `response_mime_type="application/json"` + schema.

### 7-2. Anthropic Claude Sonnet 4.6 / Haiku 4.5
- tool use / structured output 강력.
- stop_sequences로 잘림 제어 용이.
- system 메시지 분리(Constitution 적재에 최적).

### 7-3. OpenAI GPT-4o / 4o-mini
- response_format=json_schema 지원.
- tool calling 성숙.
- 비용은 상대적으로 고가.

### 7-4. 공통 설계 포인트
- **System**: Constitution (불변)
- **Developer/Tools**: Rule/Dict 모듈 + 상태 요약
- **User**: 이번 턴 입력
- **Assistant 출력**: 단계별 JSON 또는 서술.
- Planner는 JSON 강제, Writer는 자유 텍스트+끝 블록 `━━━` 기준으로 상태창 파싱.
- State Updater는 반드시 JSON 강제 (스키마 고정).

### 7-5. 토큰 예산 추정(참고)
- Constitution 500~800 tok.
- 선택된 모듈 5개 × 300~500 tok ≈ 2,500 tok.
- 상태 요약(캐릭터/주변 NPC id 골격) 1,000~2,000 tok.
- 직전 장면 요약 500 tok.
- 한 턴 총 입력 ≈ 5,000~7,000 tok → Gemini/Claude 모두 여유.

---

## 8. 합리적 기본값 (질문 생략용)

| 항목 | 기본값 | 근거 |
|---|---|---|
| 언어/프레임워크 | Python 3.11 + FastAPI + SQLAlchemy 2.x + Alembic + Jinja2 | 생태계 성숙, 3사 SDK 공식 |
| DB | SQLite (`./data/game.db`) | 프롬프트 요구 |
| 프론트 | React + Vite SPA (단일 페이지, 상태창·채팅·관리자 탭) | 시각화 유리, 1인 사용 |
| LLM 기본 | google / gemini-2.5-pro / 2.0-flash | 무료 티어 사용 |
| 프롬프트 엔진 | Jinja2 템플릿 + DB 저장본 병행 | 버저닝+편집성 |
| Retrieval Phase 1 | 태그 exact + alias + 간이 BM25, 최대 5개 | 프롬프트 기본 |
| 구조화 출력 | Planner·State=JSON 강제, Writer=텍스트 | 파싱 안정성 |
| 재시도 | Writer 2회, State 1회 | 프롬프트 명시 |
| 상태창 파싱 | `━━━` 구분자 + 정규식 | 출력 형식 고정 |
| 자동 세이브 | 매 턴 SQLite 트랜잭션 + 슬롯 3 + 수동 무제한 | 프롬프트 요구 |
| 로그 보존 | SQLite + 월별 파티션(후순위) | R8 |
| RNG | 시드 기록, numpy 기본 | R11 |
| 금지어 필터 | 서버 후처리 치환 + 경고 로그 | R9 |
| 배포 | 로컬 `uvicorn` + `npm run dev` 또는 정적 빌드 | 로컬 전용 |

---

## 9. 산출물 체크리스트 대응

| SECTION 16 요구 | 본 research.md 위치 |
|---|---|
| 요구사항 전체 분석 | §2, §3 |
| 유사 시스템 분석 | §4 |
| 기술 스택 검토 | §5 |
| 주요 위험 요소 분석 | §6 |
| LLM 파이프라인 선행 조사 | §7 |

---

## 10. 결론
- 요구사항은 고밀도·고정합. 모호점은 합리적 기본값(§8)으로 전부 결정.
- 핵심 복잡도 3축: ① 4단계 LLM 파이프라인, ② Retrieval 모듈 관리, ③ 엔티티 다수의 상태 일관성.
- 다음 단계: `plan.md` 작성 → 승인 대기.
