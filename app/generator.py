"""자소서 생성 로직"""

import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage

from prompts.templates import COVER_LETTER_PROMPT, FEEDBACK_PROMPT

load_dotenv()


class CoverLetterGenerator:
    """채용공고 분석 + RAG 검색 결과를 기반으로 자소서를 생성합니다."""

    def __init__(self):
        self.llm = ChatAnthropic(
            model=os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
            temperature=0.7,  # 창의적 글쓰기를 위해 약간 높은 temperature
            max_tokens=4096,
        )

    def generate(self, job_analysis: dict, candidate_profile: str) -> str:
        """자소서를 생성합니다.

        Args:
            job_analysis: JobParser가 추출한 채용공고 분석 결과
            candidate_profile: RAGEngine이 검색한 관련 프로필 정보

        Returns:
            생성된 자소서 텍스트
        """
        prompt = COVER_LETTER_PROMPT.format(
            job_analysis=str(job_analysis),
            candidate_profile=candidate_profile,
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content

    def get_feedback(self, cover_letter: str, keywords: list[str]) -> str:
        """생성된 자소서에 대한 피드백을 제공합니다."""
        prompt = FEEDBACK_PROMPT.format(
            keywords=", ".join(keywords),
            cover_letter=cover_letter,
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content


if __name__ == "__main__":
    gen = CoverLetterGenerator()

    # 테스트 데이터
    test_analysis = {
        "company_name": "테스트 회사",
        "position": "AI 엔지니어",
        "required_skills": ["Python", "LLM", "RAG"],
        "keywords": ["AI", "자동화", "데이터"],
    }
    test_profile = "Python 3년 경력, LangChain 프로젝트 경험, RAG 파이프라인 구축 경험"

    result = gen.generate(test_analysis, test_profile)
    print(result)
