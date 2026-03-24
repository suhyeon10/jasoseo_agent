"""Phase 2b: JD 역량-경험 매핑 모듈

자소서 작성 전 필수 단계 (Step 0-2)
- JD의 핵심 역량/우대사항 추출
- 내 경험 블록(A~P)에서 매칭 가능한 경험 탐색
- 역량별 매칭 테이블 생성, 커버리지 100% 목표
"""

import os
import json
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from app.rag_engine import RAGEngine

load_dotenv()


JD_MAPPING_PROMPT = """
당신은 JD(직무기술서) 분석 및 경험 매칭 전문가입니다.

## 채용공고 분석 결과
{job_analysis}

## 지원자 프로필 (RAG 검색 결과)
{candidate_profile}

## 작업
1. JD의 역량(행동역량 + 전문역량)을 모두 추출
2. 각 역량에 매칭되는 지원자의 경험을 찾아 연결
3. 역량 키워드를 직접 쓰지 않고, 경험 속에서 자연스럽게 드러낼 수 있는 방법 제안

## 출력 (JSON)
{{
  "required_competencies": [
    {{
      "competency": "역량명",
      "type": "행동역량|전문역량",
      "matched_experience": "매칭된 경험 요약",
      "experience_block": "경험 블록 ID (있으면)",
      "strength": "strong|moderate|weak",
      "suggestion": "자소서에서 이 역량을 드러내는 방법"
    }}
  ],
  "preferred_competencies": [
    {{ ... 동일 구조 ... }}
  ],
  "coverage_rate": "매칭된 역량 수 / 전체 역량 수 (%)",
  "gaps": ["매칭이 약한 역량 목록"],
  "gap_strategy": "부족한 역량을 보완할 전략 제안"
}}
"""


class JDMapper:
    """Phase 2b: JD 역량과 내 경험을 매핑합니다."""

    def __init__(self, rag_engine: RAGEngine):
        self.llm = ChatAnthropic(
            model=os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
            temperature=0,
        )
        self.rag_engine = rag_engine

    def map_competencies(self, job_analysis: dict) -> dict:
        """JD 역량과 내 경험을 매핑합니다.

        Args:
            job_analysis: Phase 2a에서 추출한 채용공고 분석 결과

        Returns:
            역량-경험 매핑 테이블, 커버리지율, 갭 분석
        """
        # 1. RAG로 관련 프로필 검색 (Deterministic)
        candidate_profile = self.rag_engine.search_for_job(job_analysis)

        # 2. LLM으로 매칭 판단
        prompt = JD_MAPPING_PROMPT.format(
            job_analysis=json.dumps(job_analysis, ensure_ascii=False, indent=2),
            candidate_profile=candidate_profile,
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])

        # 3. JSON 파싱
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            return json.loads(content.strip())
        except (json.JSONDecodeError, IndexError):
            return {"raw_mapping": response.content}

    def get_coverage_summary(self, mapping: dict) -> str:
        """매핑 결과를 사람이 읽기 쉬운 요약으로 반환합니다."""
        lines = []
        lines.append(f"## JD 역량 매칭 결과 (커버리지: {mapping.get('coverage_rate', 'N/A')})")
        lines.append("")

        lines.append("### 필수 역량")
        for comp in mapping.get("required_competencies", []):
            strength_icon = {"strong": "🟢", "moderate": "🟡", "weak": "🔴"}.get(
                comp.get("strength"), "⚪"
            )
            lines.append(
                f"- {strength_icon} **{comp['competency']}** ({comp['type']}): {comp.get('matched_experience', '미매칭')}"
            )

        lines.append("")
        lines.append("### 우대 역량")
        for comp in mapping.get("preferred_competencies", []):
            strength_icon = {"strong": "🟢", "moderate": "🟡", "weak": "🔴"}.get(
                comp.get("strength"), "⚪"
            )
            lines.append(
                f"- {strength_icon} **{comp['competency']}** ({comp['type']}): {comp.get('matched_experience', '미매칭')}"
            )

        if mapping.get("gaps"):
            lines.append("")
            lines.append("### 보완 필요 역량")
            for gap in mapping["gaps"]:
                lines.append(f"- 🔴 {gap}")
            lines.append(f"\n**보완 전략**: {mapping.get('gap_strategy', '')}")

        return "\n".join(lines)
