.PHONY: run run-api run-front dev lint test build-rag test-prompt setup setup-front clean

# ── 실행 ──────────────────────────────────────────
run:
	streamlit run app/main.py

run-api:
	uvicorn api.main:app --reload --port 8000

run-front:
	cd frontend && npm run dev

# B안: FastAPI + Next.js 동시 실행 (터미널 2개 필요)
dev:
	@echo "터미널 1: make run-api"
	@echo "터미널 2: make run-front"
	@echo "→ http://localhost:3000 에서 확인"

# ── 코드 품질 ─────────────────────────────────────
lint:
	black app/ prompts/ tests/ api/ 2>/dev/null || true
	isort app/ prompts/ tests/ api/ 2>/dev/null || true
	mypy app/ --ignore-missing-imports 2>/dev/null || true

test:
	python -m pytest tests/ -v

# ── RAG ───────────────────────────────────────────
build-rag:
	python -c "from app.resume_loader import load_profile_documents, split_documents; from app.rag_engine import RAGEngine; docs = load_profile_documents(); chunks = split_documents(docs); RAGEngine().build_vectorstore(chunks)"

test-prompt:
	python -c "from app.strategy_selector import StrategySelector; s = StrategySelector(); print(s.format_strategy_summary(s.select_strategies_for_all(['직무역량을 기술하세요', '지원동기를 작성하세요', '입사 후 포부를 기술하세요'])))"

# ── 설정 ──────────────────────────────────────────
setup:
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt
	cd frontend && npm install
	cp -n .env.example .env 2>/dev/null || true
	@echo "✅ 설정 완료. .env 파일에 API 키를 입력하세요."

setup-front:
	cd frontend && npm install

setup-win:
	python -m venv venv
	venv\Scripts\activate && pip install -r requirements.txt
	cd frontend && npm install
	copy .env.example .env 2>nul || echo .env already exists
	@echo ✅ 설정 완료. .env 파일에 API 키를 입력하세요.

clean:
	rm -rf vectorstore/__pycache__ .mypy_cache .pytest_cache
	find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
