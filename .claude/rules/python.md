---
paths: ["**/*.py"]
---

# Python 규칙

- type hints 필수 (함수 파라미터, 리턴 타입)
- docstring: Google style, 한국어 허용
- import 순서: stdlib → third-party → local (isort 기준)
- f-string 사용 (format(), % 금지)
- 환경변수는 os.getenv()로만 접근, 하드코딩 금지
- LLM 호출하는 함수에는 반드시 temperature 명시
- JSON 파싱 시 try-except 필수 (LLM 출력은 항상 불확실)
