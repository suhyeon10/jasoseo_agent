"""자소서 에이전트 — FastAPI 백엔드

Next.js 프론트엔드에서 호출하는 REST API.
5-Phase 파이프라인을 엔드포인트로 제공합니다.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from app.rag_engine import RAGEngine
from app.resume_loader import load_profile_documents, split_documents
from app.company_researcher import CompanyResearcher
from app.job_parser import JobParser
from app.jd_mapper import JDMapper
from app.strategy_selector import StrategySelector
from app.generator import CoverLetterGenerator
from app.validator import Validator

load_dotenv()

# ── 앱 상태 (지연 초기화) ────────────────────────

rag_engine: RAGEngine | None = None


def get_rag_engine() -> RAGEngine:
    """RAGEngine 싱글턴 — 최초 호출 시에만 초기화."""
    global rag_engine
    if rag_engine is None:
        rag_engine = RAGEngine()
    return rag_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작 시 벡터DB 로드"""
    try:
        get_rag_engine().load_vectorstore()
        print("✅ 기존 벡터DB 로드 완료")
    except Exception:
        print("⚠️ 벡터DB 없음. /api/profile/build 호출 필요")
    yield


app = FastAPI(
    title="자소서 에이전트 API",
    version="2.0.0",
    description="채용공고 → 맞춤 자소서 자동 생성 AI Agent",
    lifespan=lifespan,
)

# CORS — Next.js 프론트엔드 허용
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request/Response 모델 ─────────────────────────

class JobInput(BaseModel):
    url: str | None = None
    text: str | None = None


class ResearchInput(BaseModel):
    company_name: str
    position: str


class GenerateInput(BaseModel):
    job_url: str | None = None
    job_text: str | None = None
    company_name: str
    position: str
    questions: list[str]
    char_limit: int = 500


class ValidateInput(BaseModel):
    cover_letter: str
    jd_keywords: list[str] = []
    char_limits: tuple[int, int] = (300, 700)


class ProfileBuildInput(BaseModel):
    profile_dir: str | None = None


# ── Phase 1: 산업/회사 리서치 ─────────────────────

@app.post("/api/research")
async def research_company(input: ResearchInput):
    """Phase 1: 회사/산업 리서치"""
    researcher = CompanyResearcher()
    result = researcher.research(input.company_name, input.position)
    return {"phase": 1, "data": result}


# ── Phase 2a: 채용공고 분석 ───────────────────────

@app.post("/api/job/analyze")
async def analyze_job(input: JobInput):
    """Phase 2a: 채용공고 파싱 및 분석"""
    parser = JobParser()

    if input.url:
        result = parser.parse_url(input.url)
    elif input.text:
        result = parser.parse_text(input.text)
    else:
        raise HTTPException(status_code=400, detail="url 또는 text 필요")

    return {"phase": "2a", "data": result}


# ── Phase 2b: JD 역량 매핑 ────────────────────────

@app.post("/api/job/map")
async def map_jd(job_analysis: dict):
    """Phase 2b: JD 역량-경험 매핑"""
    mapper = JDMapper(get_rag_engine())
    mapping = mapper.map_competencies(job_analysis)
    summary = mapper.get_coverage_summary(mapping)
    return {"phase": "2b", "data": mapping, "summary": summary}


# ── Phase 3: 전략 선택 ───────────────────────────

@app.post("/api/strategy")
async def select_strategy(questions: list[str]):
    """Phase 3: 문항별 전략 자동 선택 (Deterministic — LLM 호출 없음)"""
    selector = StrategySelector()
    strategies = selector.select_strategies_for_all(questions)

    result = []
    for s in strategies:
        result.append({
            "question": s.question,
            "type": s.question_type,
            "strategy": s.strategy_name,
            "structure": s.structure,
            "rules": s.key_rules,
            "persona": s.persona_direction,
        })

    return {"phase": 3, "data": result}


# ── Phase 4: 자소서 생성 (통합 엔드포인트) ────────

@app.post("/api/generate")
async def generate_cover_letter(input: GenerateInput):
    """Phase 1~4 통합: 채용공고 → 리서치 → 매핑 → 전략 → 자소서 생성

    프론트엔드에서 한 번의 호출로 전체 파이프라인 실행.
    """
    parser = JobParser()
    researcher = CompanyResearcher()
    mapper = JDMapper(get_rag_engine())
    selector = StrategySelector()
    generator = CoverLetterGenerator()

    # Phase 1: 리서치
    company_research = researcher.research(input.company_name, input.position)

    # Phase 2a: 공고 분석
    if input.job_url:
        job_analysis = parser.parse_url(input.job_url)
    elif input.job_text:
        job_analysis = parser.parse_text(input.job_text)
    else:
        job_analysis = {"company_name": input.company_name, "position": input.position}

    # Phase 2b: JD 매핑
    jd_mapping = mapper.map_competencies(job_analysis)

    # Phase 3: 전략 선택
    strategies = selector.select_strategies_for_all(input.questions)
    strategy_text = selector.format_strategy_summary(strategies)

    # Phase 4: 프로필 검색 + 자소서 생성
    candidate_profile = get_rag_engine().search_for_job(job_analysis)

    import json
    from prompts.templates import COVER_LETTER_PROMPT
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import HumanMessage

    llm = ChatAnthropic(
        model=os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
        temperature=0.7,
        max_tokens=8192,
    )

    prompt = COVER_LETTER_PROMPT.format(
        company_research=json.dumps(company_research, ensure_ascii=False, indent=2),
        jd_mapping=json.dumps(jd_mapping, ensure_ascii=False, indent=2),
        candidate_profile=candidate_profile,
        strategy_per_question=strategy_text,
        char_limit=input.char_limit,
    )

    response = llm.invoke([HumanMessage(content=prompt)])

    return {
        "cover_letter": response.content,
        "company_research": company_research,
        "job_analysis": job_analysis,
        "jd_mapping": jd_mapping,
        "strategies": [{"question": s.question, "type": s.question_type, "strategy": s.strategy_name} for s in strategies],
    }


# ── Phase 5: 검증 ────────────────────────────────

@app.post("/api/validate")
async def validate_cover_letter(input: ValidateInput):
    """Phase 5: 자소서 품질 검증"""
    validator = Validator()
    result = validator.validate(
        input.cover_letter,
        input.jd_keywords,
        input.char_limits,
    )
    report = validator.format_report(result)

    return {
        "phase": 5,
        "passed": result.passed,
        "score": result.score,
        "report": report,
        "deterministic_checks": result.deterministic_checks,
        "llm_checks": result.llm_checks,
        "suggestions": result.suggestions,
    }


# ── 프로필 관리 ───────────────────────────────────

@app.post("/api/profile/build")
async def build_profile(input: ProfileBuildInput | None = None):
    """프로필 데이터를 벡터DB로 구축"""
    profile_dir = input.profile_dir if input else None
    docs = load_profile_documents(profile_dir) if profile_dir else load_profile_documents()

    if not docs:
        raise HTTPException(status_code=404, detail="data/my_profile/에 문서가 없습니다")

    chunks = split_documents(docs)
    get_rag_engine().build_vectorstore(chunks)

    return {"message": f"✅ {len(docs)}개 문서, {len(chunks)}개 청크 → 벡터DB 구축 완료"}


@app.get("/api/profile/status")
async def profile_status():
    """프로필 벡터DB 상태 확인"""
    try:
        get_rag_engine().load_vectorstore()
        return {"loaded": True}
    except Exception:
        return {"loaded": False}


# ── 헬스체크 ──────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}
