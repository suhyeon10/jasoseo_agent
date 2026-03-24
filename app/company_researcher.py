"""Phase 1: 산업/회사 리서치 모듈

자소서 작성 전 필수 단계 (Step 0-1)
- 지원 회사의 산업 동향, 신사업, 투자 계획, 기술 트렌드 조사
- 밀로 전략의 "산업 → 회사의 위치 → 내가 하고 싶은 역할" 흐름에 활용
"""

import os
import json
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage

load_dotenv()


RESEARCH_PROMPT = """
당신은 취업 준비를 위한 기업 리서치 전문가입니다.

아래 회사 정보와 웹 검색 결과를 바탕으로, 자소서 작성에 활용할 수 있는 기업 분석을 수행하세요.

## 회사 정보
- 회사명: {company_name}
- 지원 직무: {position}

## 수집된 웹 데이터
{web_data}

## 분석 항목 (JSON으로 출력)
1. industry_trends: 해당 산업의 최근 동향 (3가지)
2. company_news: 회사 최근 뉴스/신사업/투자 (3가지)
3. tech_trends: 해당 직무 관련 기술 트렌드 (3가지)
4. company_values: 회사가 강조하는 가치/문화
5. company_position: 산업 내 회사의 위치/강점
6. connection_points: "산업 → 회사 → 내가 기여할 수 있는 역할" 연결 포인트 (2~3가지)
7. keywords_for_closing: 자소서 마무리(발휘방안/포부)에 녹일 수 있는 키워드 (5가지)
"""


class CompanyResearcher:
    """Phase 1: 지원 회사/산업 리서치"""

    def __init__(self):
        self.llm = ChatAnthropic(
            model=os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
            temperature=0,
        )

    def search_web(self, query: str) -> str:
        """간단한 웹 검색 (실제로는 SerpAPI/Google Search API 등으로 교체 권장)"""
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        try:
            url = f"https://www.google.com/search?q={query}&hl=ko"
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            # 검색 결과 텍스트 추출
            results = []
            for div in soup.find_all("div", class_="BNeawe")[:5]:
                text = div.get_text(strip=True)
                if len(text) > 30:
                    results.append(text)
            return "\n".join(results) if results else "검색 결과 없음"
        except Exception as e:
            return f"검색 실패: {e}"

    def research(self, company_name: str, position: str) -> dict:
        """회사/산업 리서치 수행

        Args:
            company_name: 회사명
            position: 지원 직무

        Returns:
            산업 동향, 회사 뉴스, 기술 트렌드 등 구조화된 리서치 결과
        """
        # 1. 웹 검색으로 데이터 수집 (Deterministic)
        queries = [
            f"{company_name} 최근 뉴스 2026",
            f"{company_name} {position} 채용",
            f"{company_name} 신사업 투자 기술",
            f"{company_name} 기업문화 비전",
        ]

        web_data = []
        for q in queries:
            result = self.search_web(q)
            web_data.append(f"[검색: {q}]\n{result}")

        web_data_text = "\n\n".join(web_data)

        # 2. LLM으로 분석 (이 부분만 LLM 사용)
        prompt = RESEARCH_PROMPT.format(
            company_name=company_name,
            position=position,
            web_data=web_data_text,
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
            return {"raw_research": response.content}


if __name__ == "__main__":
    researcher = CompanyResearcher()
    result = researcher.research("CJ올리브네트웍스", "AI 엔지니어")
    print(json.dumps(result, ensure_ascii=False, indent=2))
