# 자소서 에이전트 — Claude Code 프로젝트 규칙

## 프로젝트 개요
채용공고 입력 → 5-Phase 파이프라인으로 맞춤 자소서를 자동 생성하는 AI Agent.
기술: Python 3.11+ / LangChain / Claude API / ChromaDB / Streamlit

## 핵심 규칙

### 아키텍처
- 5-Phase 파이프라인 순서를 반드시 지킨다: Research → Mapping → Strategy → Generate → Validate
- LLM 호출은 최소화 (최대 5회). 나머지는 Deterministic 코드로 처리
- strategy_selector.py는 100% Deterministic (LLM 호출 금지)
- 새 모듈 추가 시 docs/ARCHITECTURE.md의 Deterministic vs LLM 분리표 업데이트

### 자소서 품질 규칙
- 글쓰기 3대 원칙: 경험 구조화 / 판단 과정 우선 / 문제 해결 흐름
- 핵심 인물상: "문제가 터지기 전에 미리 구조를 설계하고 개선하는 사람"
- AI 유사성 7패턴 체크는 validator.py에서 처리
- prompts/writing_rules.py의 상수를 수정하면 모든 프롬프트에 자동 반영됨

### 코드 스타일
- Python: Black formatter, isort, type hints 필수
- docstring: Google style, 한국어 OK
- 환경변수: .env (gitignore), .env.example은 커밋
- 테스트: pytest, tests/ 폴더

### 데이터 보안
- data/my_profile/ 안의 개인정보 파일은 절대 커밋하지 않음 (.gitignore 확인)
- API 키는 .env에만 저장, 코드에 하드코딩 금지
- 지원서 히스토리, 경험 블록 원본은 Obsidian에서만 관리

### 자체 검증 루프 (#4)
- 코드 변경 후 반드시 `make lint` 실행
- 프롬프트 수정 후 `make test-prompt` 로 샘플 생성 테스트
- 새 모듈 추가 시 tests/에 테스트 파일 작성

### 커밋 규칙
- feat: 새 기능 / fix: 버그 / docs: 문서 / refactor: 리팩토링 / test: 테스트
- 한국어 커밋 메시지 OK

## 자주 쓰는 명령어
```bash
make run          # Streamlit 앱 실행
make lint         # Black + isort + mypy
make test         # pytest 실행
make build-rag    # 프로필 데이터 → 벡터DB 구축
make test-prompt  # 샘플 자소서 생성 테스트
```

## 파일 구조 요약
- app/ — 5-Phase 모듈 (company_researcher → job_parser → jd_mapper → strategy_selector → generator → validator)
- prompts/ — 프롬프트 템플릿 + 글쓰기 규칙 + 전략
- data/my_profile/ — RAG용 경험 데이터 (개인정보 — gitignore)
- docs/ — 설계 문서
