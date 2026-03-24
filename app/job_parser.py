"""채용공고 파싱 및 키워드 추출 모듈"""

import os
import json
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage

from prompts.templates import JOB_ANALYSIS_PROMPT

load_dotenv()


class JobParser:
    """채용공고를 파싱하고 핵심 정보를 추출합니다."""

    def __init__(self):
        self.llm = ChatAnthropic(
            model=os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
            temperature=0,
        )

    def fetch_from_url(self, url: str) -> str:
        """URL에서 채용공고 텍스트를 가져옵니다."""
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # 불필요한 태그 제거
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)

        # 너무 긴 경우 앞부분만 사용
        if len(text) > 5000:
            text = text[:5000]

        return text

    def analyze(self, job_text: str) -> dict:
        """채용공고 텍스트를 분석하여 구조화된 정보를 추출합니다."""
        prompt = JOB_ANALYSIS_PROMPT.format(job_posting=job_text)
        response = self.llm.invoke([HumanMessage(content=prompt)])

        # JSON 파싱
        try:
            content = response.content
            # ```json ... ``` 블록 추출
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            return json.loads(content.strip())
        except (json.JSONDecodeError, IndexError):
            return {"raw_analysis": response.content}

    def parse_url(self, url: str) -> dict:
        """URL에서 채용공고를 가져와 분석합니다."""
        text = self.fetch_from_url(url)
        return self.analyze(text)

    def parse_text(self, text: str) -> dict:
        """직접 입력된 채용공고 텍스트를 분석합니다."""
        return self.analyze(text)


if __name__ == "__main__":
    parser = JobParser()
    # 테스트
    sample = """
    [AI 엔지니어 채용]
    - Python, PyTorch, TensorFlow 필수
    - LLM/RAG 경험 우대
    - 3년 이상 경력
    """
    result = parser.analyze(sample)
    print(json.dumps(result, ensure_ascii=False, indent=2))
