"""이력서 및 프로필 데이터 로딩 모듈"""

import os
from pathlib import Path
from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader,
    PyPDFLoader,
    UnstructuredMarkdownLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter


PROFILE_DIR = Path(__file__).parent.parent / "data" / "my_profile"


def load_profile_documents(profile_dir: str | Path = PROFILE_DIR) -> list:
    """프로필 디렉토리에서 모든 문서를 로드합니다.

    지원 형식: .md, .txt, .pdf
    """
    profile_dir = Path(profile_dir)
    documents = []

    # Markdown 파일 로드
    md_files = list(profile_dir.glob("*.md"))
    for f in md_files:
        loader = UnstructuredMarkdownLoader(str(f))
        documents.extend(loader.load())

    # 텍스트 파일 로드
    txt_files = list(profile_dir.glob("*.txt"))
    for f in txt_files:
        loader = TextLoader(str(f), encoding="utf-8")
        documents.extend(loader.load())

    # PDF 파일 로드
    pdf_files = list(profile_dir.glob("*.pdf"))
    for f in pdf_files:
        loader = PyPDFLoader(str(f))
        documents.extend(loader.load())

    print(f"✅ {len(documents)}개 문서 로드 완료 (from {profile_dir})")
    return documents


def split_documents(documents: list, chunk_size: int = 500, chunk_overlap: int = 50) -> list:
    """문서를 청크 단위로 분할합니다."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n### ", "\n\n", "\n", " "],
    )
    chunks = splitter.split_documents(documents)
    print(f"✅ {len(chunks)}개 청크로 분할 완료")
    return chunks


if __name__ == "__main__":
    docs = load_profile_documents()
    chunks = split_documents(docs)
    for i, chunk in enumerate(chunks[:3]):
        print(f"\n--- Chunk {i+1} ---")
        print(chunk.page_content[:200])
