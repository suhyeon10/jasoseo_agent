# 자소서 에이전트 — AI 시스템 설계 문서 v2

## 1. 설계 철학

> "효과적인 AI 시스템은 가능한 한 적은 AI를 사용한다"

이 프로젝트의 핵심 원칙:
1. **결정론적 로직과 LLM을 명확히 분리** — LLM은 비용이 들고 불확실하므로 필수적인 곳에만 사용
2. **자소서는 전략이다** — 단순 텍스트 생성이 아니라, 사전 조사 → JD 매핑 → 전략 선택 → 생성 → 검증의 체계적 파이프라인
3. **글쓰기 3대 원칙** — 경험 구조화 / 판단 과정 우선 / 문제 해결 흐름 설계

---

## 2. 인지 아키텍처 (Cognitive Architecture)

기존 단순 3-Chain 구조에서 **5-Phase 파이프라인**으로 확장.
자소서 작성 전 필수 3단계(Step 0)를 시스템에 내장한다.

```
┌─────────────────────────────────────────────────────────────────────┐
│                        📥 INPUT LAYER                               │
│   채용공고 URL/텍스트  |  내 프로필 (MD/PDF)  |  경험 블록 (A~P)     │
│   자소서 전략 문서     |  지원서 히스토리      |  문항 가이드          │
└───────────┬──────────────────┬────────────────────┬─────────────────┘
            │                  │                    │
════════════╪══════════════════╪════════════════════╪═════════════════
            ▼                  ▼                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                PHASE 1: 산업/회사 리서치 (Step 0-1)                  │
│                                                                     │
│   ⚙️ Web Scraper ──▶ 🧠 LLM: 산업 동향/신사업/기술 트렌드 분석      │
│                        │                                            │
│   Output: company_research = {                                      │
│     industry_trends, new_business, tech_trends,                     │
│     company_position, recent_news                                   │
│   }                                                                 │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                PHASE 2: JD 역량 매핑 (Step 0-2)                     │
│                                                                     │
│   🧠 LLM: 채용공고 분석 ──▶ ⚙️ 역량 추출 (Deterministic)           │
│                                    │                                │
│                              ⚙️ 벡터DB 검색 (경험 블록 매칭)        │
│                                    │                                │
│                              🧠 LLM: 역량별 경험 매칭 판단          │
│                                                                     │
│   Output: jd_mapping = {                                            │
│     required_skills → matched_experiences,                          │
│     preferred_skills → matched_experiences,                         │
│     coverage_rate: "85%",                                           │
│     gaps: ["부족한 역량"]                                            │
│   }                                                                 │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                PHASE 3: 전략 선택 (Step 0-3)                        │
│                                                                     │
│   ⚙️ Deterministic: 문항 유형 분류                                  │
│        │                                                            │
│        ├─ 직무역량/지식기술 → KKK+STAR 또는 STAR-F                  │
│        ├─ 프로젝트/문제해결 → STAR 또는 3C4P                        │
│        ├─ 가치관/성격/장단점 → 두괄식 + 스토리텔링                   │
│        ├─ 지원동기 → KKK (기업이해 → 접점 → 기여)                   │
│        └─ 입사 후 포부 → 단기(1~2년) → 중기(3~5년)                  │
│                                                                     │
│   Output: strategy_per_question = [                                 │
│     { question: "...", type: "직무역량", strategy: "KKK+STAR" },    │
│     { question: "...", type: "지원동기", strategy: "KKK" },         │
│   ]                                                                 │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                PHASE 4: 자소서 생성 (LLM Core)                      │
│                                                                     │
│   INPUT:                                                            │
│     company_research (Phase 1)                                      │
│     jd_mapping (Phase 2)                                            │
│     strategy_per_question (Phase 3)                                 │
│     writing_rules (글쓰기 3대 원칙 + 세부 규칙)                      │
│                                                                     │
│   🧠 LLM: 문항별 자소서 생성                                        │
│     - 선택된 전략 구조 적용 (KKK+STAR, 3C4P, etc.)                  │
│     - 글쓰기 3대 원칙 준수                                          │
│     - 판단 과정 우선 ("왜 이걸 선택했는지")                          │
│     - 수치/지표 활용                                                │
│     - 핵심 방향: "사전에 구조를 설계하는 사람"                       │
│                                                                     │
│   Output: draft_cover_letter (문항별 400~600자)                     │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                PHASE 5: 검증 & 피드백 (Quality Gate)                │
│                                                                     │
│   ⚙️ Deterministic 체크:                                            │
│     □ 글자수 범위 준수                                               │
│     □ 중간점(·) 0개                                                 │
│     □ 시제 규칙 (과거/현재/미래)                                     │
│     □ "~했습니다" 4문장 연속 금지                                    │
│                                                                     │
│   🧠 LLM 체크:                                                      │
│     □ AI 유사성 7가지 패턴 검출                                      │
│     □ JD 역량 매칭 커버리지 100%                                     │
│     □ 각 문항 발휘방안/미래 연결 포함                                │
│     □ 경험 간 자연스러운 연결 (나열 금지)                            │
│     □ 감정/판단 동기 최소 1곳 포함                                   │
│                                                                     │
│   Output: {                                                         │
│     final_letter, feedback_report,                                  │
│     ai_similarity_score, jd_coverage_rate                           │
│   }                                                                 │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ 🔄 FEEDBACK LOOP      │
                    │ 사용자 수정 → 재생성   │──── Phase 4로 복귀
                    │ or 피드백 반영 재작성   │
                    └───────────────────────┘
```

---

## 3. 결정론적 로직 vs LLM 분리 (v2)

| 처리 단계 | 방식 | 이유 |
|-----------|------|------|
| URL 크롤링 | ⚙️ Deterministic | HTTP 요청 |
| HTML 파싱/정리 | ⚙️ Deterministic | BeautifulSoup |
| PDF/MD 파일 로딩 | ⚙️ Deterministic | 파일 I/O |
| 텍스트 분할 (Chunking) | ⚙️ Deterministic | 고정 규칙 |
| 임베딩 생성 | ⚙️ API (비 LLM) | 임베딩 모델 |
| 벡터 유사도 검색 | ⚙️ Deterministic | 코사인 유사도 |
| 문항 유형 분류 | ⚙️ Deterministic | 키워드 기반 규칙 매칭 |
| 전략 선택 | ⚙️ Deterministic | 유형→전략 매핑 테이블 |
| 글자수/시제/중간점 체크 | ⚙️ Deterministic | 정규식/카운팅 |
| "~했습니다" 연속 체크 | ⚙️ Deterministic | 패턴 매칭 |
| **산업/회사 동향 분석** | 🧠 LLM | 비정형 웹 데이터 요약 |
| **채용공고 구조화** | 🧠 LLM | 비정형 → JSON |
| **역량-경험 매칭 판단** | 🧠 LLM | 의미적 관련성 |
| **자소서 텍스트 생성** | 🧠 LLM | 창의적 글쓰기 |
| **AI 유사성/품질 검증** | 🧠 LLM | 문맥 이해 필요 |

**LLM 호출**: 최대 5회 (리서치 1 + 분석 1 + 매칭 1 + 생성 1 + 검증 1)

---

## 4. 소프트웨어 설계 패턴

### 4.1 책임 연쇄 패턴 (Chain of Responsibility)

5-Phase 파이프라인. 각 Phase는 독립 모듈.

```
Phase 1 (Research) → Phase 2 (Mapping) → Phase 3 (Strategy) → Phase 4 (Generate) → Phase 5 (Validate)
```

### 4.2 전략 패턴 (Strategy Pattern)

두 가지 수준에서 적용:

**A. LLM 제공자 전략** — Claude / GPT-4o 교체 가능
```python
class LLMStrategy:
    def generate(self, prompt: str) -> str: ...

class ClaudeStrategy(LLMStrategy): ...
class OpenAIStrategy(LLMStrategy): ...
```

**B. 자소서 작성 전략** — 문항 유형별 전략 자동 선택
```python
class WritingStrategy:
    def get_structure(self) -> str: ...
    def get_rules(self) -> list: ...

class KKKStarStrategy(WritingStrategy):
    """직무역량/지식기술 문항용"""

class StarFStrategy(WritingStrategy):
    """발휘방안 강조형"""

class ThreeCFourPStrategy(WritingStrategy):
    """성과 집중형"""

class HybridStrategy(WritingStrategy):
    """두괄식 + 스토리텔링 (가치관/성격)"""
```

### 4.3 퍼사드 패턴 (Facade Pattern)

```
사용자 → [Streamlit UI (Facade)]
              ├── CompanyResearcher  (Phase 1)
              ├── JDMapper           (Phase 2)
              ├── StrategySelector   (Phase 3)
              ├── CoverLetterGenerator (Phase 4)
              └── QualityValidator   (Phase 5)
```

---

## 5. 프로젝트 구조 (v2)

```
jasoseo-agent/
├── app/
│   ├── main.py                 # Streamlit UI (Facade)
│   ├── company_researcher.py   # Phase 1: 산업/회사 리서치
│   ├── job_parser.py           # Phase 2a: 채용공고 파싱
│   ├── jd_mapper.py            # Phase 2b: JD 역량-경험 매핑
│   ├── strategy_selector.py    # Phase 3: 문항별 전략 선택
│   ├── generator.py            # Phase 4: 자소서 생성
│   ├── validator.py            # Phase 5: 품질 검증
│   ├── rag_engine.py           # RAG 파이프라인
│   └── resume_loader.py        # 프로필 데이터 로딩
├── prompts/
│   ├── templates.py            # 프롬프트 템플릿
│   ├── writing_rules.py        # 글쓰기 3대 원칙 + 세부 규칙
│   └── strategies.py           # 작성 전략별 프롬프트
├── data/
│   ├── my_profile/             # 이력서, 경험 블록
│   ├── job_postings/           # 저장된 채용공고
│   └── strategies/             # 자소서 전략 문서 (KKK+STAR, 밀로, 3C4P)
├── vectorstore/
├── docs/
│   ├── ARCHITECTURE.md         # 이 문서
│   └── architecture.mermaid
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 6. 글쓰기 규칙 시스템

### 6.1 글쓰기 3대 원칙 (시스템 프롬프트에 내장)

| 원칙 | 규칙 | 검증 방법 |
|------|------|----------|
| 경험 구조화 | 나열 금지, 인식→판단→실행→결과 흐름 | LLM 검증 |
| 판단 과정 우선 | "왜 선택했는지" 판단 근거 필수 | LLM 검증 |
| 문제 해결 흐름 | 문제↔솔루션 1:1 대응 | LLM 검증 |

### 6.2 핵심 인물상

> "문제가 터지기 전에 미리 구조를 설계하고 개선하는 사람"

이 방향이 모든 문항에 일관되게 드러나야 함:
- "먼저 리스크를 정의했다"
- "설계 단계에서 적용했다"
- "반복되기 전에 구조를 전환했다"

### 6.3 AI 유사성 제거 체크 (Deterministic + LLM)

| 패턴 | 검출 방법 | 기준 |
|------|----------|------|
| "~이 아니라 ~" 대조 구문 | ⚙️ 정규식 | 문항당 2회 이상 → 경고 |
| "N개 축으로 나눠 접근" | ⚙️ 정규식 | 전체에서 1회 초과 → 경고 |
| "~했습니다" 연속 종결 | ⚙️ 패턴 매칭 | 4문장 연속 → 경고 |
| 마무리 표현 반복 | ⚙️ 해시 비교 | 문항간 동일 표현 → 경고 |
| 문항 간 톤 균일성 | 🧠 LLM | 전체 리듬 평가 |
| 감정/생각 부재 | 🧠 LLM | 각 문항 최소 1곳 |
| "기여하겠습니다" 반복 | ⚙️ 정규식 | 2회 이상 → 변주 제안 |

---

## 7. 문항 유형별 전략 매핑

| 문항 유형 | 추천 전략 | 구조 | 핵심 |
|-----------|----------|------|------|
| 직무역량/지식기술 | KKK+STAR 또는 STAR-F | 결론→근거(STAR)→강조 | 경험 → 발휘방안 연결 |
| 이수과목/교육 | 학습→내용→산출물→활용 | 커스텀 | "무엇을 할 수 있는가" |
| 프로젝트/문제해결 | STAR 또는 3C4P | A(행동) 최대 분량 | 정량 성과 필수 |
| 가치관/성격/장단점 | 두괄식+스토리텔링 | 선언→에피소드→태도 | 구체적 에피소드 |
| 지원동기 | KKK | 기업이해→접점→기여 | "왜 이 회사인가" |
| 입사 후 포부 | 단기→중기 | 1~2년→3~5년 | 실제 직무 활동 반영 |

---

## 8. 데이터 흐름 요약 (v2)

```
[채용공고 URL] ──scrape──▶ [Clean Text]
                                │
         ┌──────────────────────┼──────────────────────┐
         ▼                      ▼                      ▼
   🧠 산업/회사 리서치     🧠 공고 분석(JSON)     ⚙️ 문항 유형 분류
   (Phase 1)              (Phase 2a)             (Phase 3)
         │                      │                      │
         │                 keywords/skills              │
         │                      │                      │
         │            ⚙️ 벡터DB 검색 ◀── [ChromaDB] ◀── [경험 블록 A~P]
         │                      │
         │               🧠 역량-경험 매핑
         │               (Phase 2b)
         │                      │
         ▼                      ▼                      ▼
    ┌────────────────────────────────────────────────────────┐
    │              🧠 자소서 생성 (Phase 4)                   │
    │                                                        │
    │  company_research + jd_mapping + strategy + rules      │
    │  → 문항별 자소서 생성                                   │
    └────────────────────────┬───────────────────────────────┘
                             │
                             ▼
    ┌────────────────────────────────────────────────────────┐
    │              Phase 5: 품질 검증                         │
    │                                                        │
    │  ⚙️ 글자수/시제/중간점/연속종결 체크                     │
    │  🧠 AI유사성/역량커버리지/감정부재 체크                   │
    │  → feedback_report + ai_similarity_score               │
    └────────────────────────┬───────────────────────────────┘
                             │
                        🔄 Feedback Loop
```

---

## 9. 비용 추정 (v2)

| Phase | 작업 | 모델 | 예상 토큰 | 비용/회 |
|-------|------|------|----------|---------|
| 1 | 산업/회사 리서치 | Claude Sonnet | ~3K in + ~1K out | ~$0.01 |
| 2a | 채용공고 분석 | Claude Sonnet | ~2K in + ~1K out | ~$0.01 |
| 2b | 역량-경험 매핑 | Claude Sonnet | ~4K in + ~2K out | ~$0.02 |
| 4 | 자소서 생성 | Claude Sonnet | ~5K in + ~3K out | ~$0.03 |
| 5 | 품질 검증 | Claude Sonnet | ~4K in + ~1K out | ~$0.02 |
| - | 임베딩 | text-embedding-3-small | ~5K tokens | ~$0.001 |
| **총** | | | | **~$0.09** |

월 30회 사용 시 약 $2.7. 자소서 품질 대비 매우 합리적.

---

## 10. v2 → v3 확장 (예정)

### 멀티 에이전트 오케스트레이션 (LangGraph)

```
[Orchestrator Agent]
    ├── [Researcher Agent]  — Phase 1 자동화 + 실시간 뉴스 모니터링
    ├── [Matcher Agent]     — 공고 자동 크롤링 + 매칭 점수 산출
    ├── [Writer Agent]      — 전략 기반 자소서 생성
    ├── [Reviewer Agent]    — AI 유사성 + 품질 검증
    └── [Coach Agent]       — 면접 예상 질문 생성 + 모의 면접
```
