"""자소서 에이전트 - Streamlit 앱"""

import sys
from pathlib import Path

# 프로젝트 루트를 path에 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from app.resume_loader import load_profile_documents, split_documents
from app.rag_engine import RAGEngine
from app.job_parser import JobParser
from app.generator import CoverLetterGenerator


# --- 페이지 설정 ---
st.set_page_config(
    page_title="자소서 에이전트",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 자소서 에이전트")
st.caption("채용공고를 입력하면, 내 경력 기반 맞춤 자소서를 생성합니다.")


# --- 세션 상태 초기화 ---
if "rag_engine" not in st.session_state:
    st.session_state.rag_engine = RAGEngine()
if "profile_loaded" not in st.session_state:
    st.session_state.profile_loaded = False
if "generated_letter" not in st.session_state:
    st.session_state.generated_letter = None


# --- 사이드바: 프로필 관리 ---
with st.sidebar:
    st.header("📋 내 프로필")

    if st.button("프로필 데이터 로드 (data/my_profile/)", use_container_width=True):
        with st.spinner("프로필 데이터를 벡터DB로 구축 중..."):
            docs = load_profile_documents()
            if docs:
                chunks = split_documents(docs)
                st.session_state.rag_engine.build_vectorstore(chunks)
                st.session_state.profile_loaded = True
                st.success(f"✅ {len(docs)}개 문서, {len(chunks)}개 청크 등록 완료!")
            else:
                st.warning("⚠️ data/my_profile/ 폴더에 문서를 추가해주세요.")

    if st.button("기존 벡터DB 불러오기", use_container_width=True):
        try:
            st.session_state.rag_engine.load_vectorstore()
            st.session_state.profile_loaded = True
            st.success("✅ 기존 벡터DB 로드 완료!")
        except Exception as e:
            st.error(f"벡터DB 로드 실패: {e}")

    st.divider()

    if st.session_state.profile_loaded:
        st.success("프로필 등록됨 ✅")
    else:
        st.warning("프로필 미등록 ⚠️")


# --- 메인 화면 ---
tab1, tab2 = st.tabs(["📝 자소서 생성", "📊 분석 결과"])

with tab1:
    st.subheader("채용공고 입력")

    input_method = st.radio(
        "입력 방식",
        ["URL로 가져오기", "직접 입력"],
        horizontal=True,
    )

    job_text = ""
    if input_method == "URL로 가져오기":
        url = st.text_input("채용공고 URL", placeholder="https://...")
        if url and st.button("공고 가져오기"):
            parser = JobParser()
            with st.spinner("채용공고를 가져오는 중..."):
                job_text = parser.fetch_from_url(url)
                st.session_state.job_text = job_text
                st.text_area("가져온 공고 내용", job_text, height=300)
    else:
        job_text = st.text_area(
            "채용공고 내용 붙여넣기",
            height=300,
            placeholder="채용공고 전문을 여기에 붙여넣으세요...",
        )
        st.session_state.job_text = job_text

    st.divider()

    if st.button("🚀 자소서 생성", type="primary", use_container_width=True):
        if not st.session_state.profile_loaded:
            st.error("먼저 사이드바에서 프로필을 등록해주세요!")
        elif not st.session_state.get("job_text"):
            st.error("채용공고를 입력해주세요!")
        else:
            parser = JobParser()
            generator = CoverLetterGenerator()

            with st.spinner("1/3 - 채용공고 분석 중..."):
                analysis = parser.analyze(st.session_state.job_text)
                st.session_state.job_analysis = analysis

            with st.spinner("2/3 - 내 프로필에서 관련 경험 검색 중..."):
                profile = st.session_state.rag_engine.search_for_job(analysis)

            with st.spinner("3/3 - 자소서 생성 중..."):
                letter = generator.generate(analysis, profile)
                st.session_state.generated_letter = letter

            st.success("자소서 생성 완료!")

    # 생성 결과 표시
    if st.session_state.generated_letter:
        st.divider()
        st.subheader("생성된 자소서")
        edited_letter = st.text_area(
            "수정 가능합니다",
            st.session_state.generated_letter,
            height=600,
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("📋 복사", use_container_width=True):
                st.code(edited_letter)
                st.info("위 텍스트를 선택하여 복사하세요.")
        with col2:
            if st.button("💬 피드백 받기", use_container_width=True):
                generator = CoverLetterGenerator()
                keywords = st.session_state.get("job_analysis", {}).get("keywords", [])
                with st.spinner("피드백 생성 중..."):
                    feedback = generator.get_feedback(edited_letter, keywords)
                    st.markdown(feedback)

with tab2:
    if "job_analysis" in st.session_state:
        st.subheader("채용공고 분석 결과")
        st.json(st.session_state.job_analysis)
    else:
        st.info("자소서를 생성하면 분석 결과가 여기에 표시됩니다.")
