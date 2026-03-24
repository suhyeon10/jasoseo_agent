"""RAG 파이프라인 - 임베딩, 벡터 저장, 검색"""

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

load_dotenv()

VECTORSTORE_DIR = Path(__file__).parent.parent / "vectorstore"


class RAGEngine:
    """프로필 데이터 기반 RAG 엔진"""

    def __init__(self, persist_dir: str | Path = VECTORSTORE_DIR):
        self.persist_dir = str(persist_dir)
        self.embeddings = OpenAIEmbeddings(
            model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
        )
        self.vectorstore = None

    def build_vectorstore(self, chunks: list) -> None:
        """문서 청크를 임베딩하여 벡터DB에 저장합니다."""
        self.vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_dir,
        )
        print(f"✅ 벡터DB 구축 완료 ({len(chunks)}개 청크, 저장: {self.persist_dir})")

    def load_vectorstore(self) -> None:
        """기존 벡터DB를 로드합니다."""
        self.vectorstore = Chroma(
            persist_directory=self.persist_dir,
            embedding_function=self.embeddings,
        )
        print("✅ 기존 벡터DB 로드 완료")

    def search(self, query: str, k: int = 5) -> list:
        """쿼리와 관련된 프로필 정보를 검색합니다."""
        if not self.vectorstore:
            self.load_vectorstore()

        results = self.vectorstore.similarity_search(query, k=k)
        return results

    def search_for_job(self, job_analysis: dict, k: int = 5) -> str:
        """채용공고 분석 결과를 기반으로 관련 프로필 정보를 검색합니다."""
        queries = []

        # 필수 스킬 기반 검색
        if job_analysis.get("required_skills"):
            queries.append(" ".join(job_analysis["required_skills"]))

        # 주요 업무 기반 검색
        if job_analysis.get("key_responsibilities"):
            queries.append(" ".join(job_analysis["key_responsibilities"]))

        # 키워드 기반 검색
        if job_analysis.get("keywords"):
            queries.append(" ".join(job_analysis["keywords"]))

        all_results = []
        seen = set()
        for query in queries:
            results = self.search(query, k=k)
            for doc in results:
                content = doc.page_content
                if content not in seen:
                    seen.add(content)
                    all_results.append(content)

        return "\n\n---\n\n".join(all_results)


if __name__ == "__main__":
    engine = RAGEngine()
    # 테스트: 벡터DB 로드 후 검색
    try:
        engine.load_vectorstore()
        results = engine.search("AI 엔지니어 프로젝트 경험")
        for r in results:
            print(r.page_content[:200])
            print("---")
    except Exception as e:
        print(f"벡터DB가 아직 없습니다. 먼저 프로필을 등록하세요: {e}")
