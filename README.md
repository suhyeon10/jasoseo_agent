# 🤖 자소서 에이전트 (Jasoseo Agent)

> 채용공고 URL만 입력하면, 내 경력·프로젝트·기술스택 기반으로 맞춤형 자기소개서를 자동 생성하는 AI Agent

## 왜 만들었는가?

취업 준비 중 매번 자소서를 처음부터 쓰는 건 비효율적이다.
내 경력 데이터를 RAG로 구축하고, 채용공고를 분석해서 **직무에 최적화된 자소서 초안**을 자동 생성한다.

## 핵심 기능

### v1.0 - MVP
- **내 프로필 RAG 구축**: 이력서, 프로젝트 경험, 기술 스택을 벡터DB에 저장
- **채용공고 분석**: URL 또는 텍스트 입력 → 직무 요구사항·키워드 자동 추출
- **자소서 자동 생성**: 공고 요구사항 × 내 경력을 매칭하여 항목별 초안 작성
- **Streamlit UI**: 간단한 웹 인터페이스로 입력 → 생성 → 수정 → 복사

### v2.0 - 확장 (예정)
- 합격자 자소서 패턴 분석 및 반영
- 채용공고 크롤링 + 자동 매칭 (지원 추천도 점수)
- 자소서 피드백 (강점/약점 분석)
- 면접 예상 질문 생성

## 기술 스택

| 구분 | 기술 |
|------|------|
| LLM | Claude API (Anthropic) / OpenAI GPT-4o |
| RAG Framework | LangChain |
| Vector DB | ChromaDB |
| Embedding | OpenAI text-embedding-3-small |
| Web Scraping | BeautifulSoup4 + requests |
| Frontend | Streamlit |
| Language | Python 3.11+ |

## 프로젝트 구조

```
jasoseo-agent/
├── app/
│   ├── main.py              # Streamlit 앱 진입점
│   ├── rag_engine.py         # RAG 파이프라인 (임베딩, 검색, 생성)
│   ├── job_parser.py         # 채용공고 파싱 및 키워드 추출
│   ├── resume_loader.py      # 이력서/프로필 데이터 로딩
│   └── generator.py          # 자소서 생성 로직
├── data/
│   ├── my_profile/           # 내 이력서, 프로젝트 설명 등 (Markdown/PDF)
│   └── job_postings/         # 저장된 채용공고
├── vectorstore/              # ChromaDB 저장소
├── prompts/
│   └── templates.py          # 프롬프트 템플릿
├── tests/
│   └── test_generator.py     # 테스트 코드
├── .env.example              # API 키 템플릿
├── requirements.txt
└── README.md
```

## 빠른 시작

```bash
# 1. 클론
git clone https://github.com/yourusername/jasoseo-agent.git
cd jasoseo-agent

# 2. 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 의존성 설치
pip install -r requirements.txt

# 4. 환경변수 설정
cp .env.example .env
# .env 파일에 API 키 입력

# 5. 내 프로필 데이터 추가
# data/my_profile/ 폴더에 이력서, 프로젝트 설명 등을 Markdown 또는 PDF로 저장

# 6. 실행
streamlit run app/main.py
```

## 사용 흐름

```
1. 내 프로필 업로드 → 벡터DB 구축 (최초 1회)
2. 채용공고 URL 입력
3. AI가 공고 분석 → 핵심 키워드 추출
4. 내 경력과 매칭 → 자소서 항목별 초안 생성
5. 수정/보완 후 복사하여 지원
```

## 로드맵

- [x] 프로젝트 초기 세팅
- [ ] 프로필 데이터 RAG 파이프라인 구축
- [ ] 채용공고 파서 구현
- [ ] 자소서 생성 프롬프트 설계
- [ ] Streamlit MVP UI
- [ ] 합격자 자소서 패턴 분석 (v2)
- [ ] 채용공고 자동 크롤링 + 매칭 점수 (v2)

## 라이선스

MIT License

---

*이 프로젝트는 AI 엔지니어 포트폴리오 프로젝트이자, 실제 취업 준비에 활용하기 위해 만들었습니다.*
