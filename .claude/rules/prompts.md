---
paths: ["prompts/**"]
---

# 프롬프트 규칙

- 프롬프트 수정 시 반드시 writing_rules.py의 상수와 일관성 유지
- 새 프롬프트 추가 시 templates.py에 Phase 번호 주석 필수
- temperature: 분석/검증 = 0, 생성 = 0.7
- 프롬프트에 "절대 없는 경험을 지어내지 않음" 제약 반드시 포함
- AI 유사성 회피 규칙은 생성 프롬프트에 항상 포함
- 글쓰기 3대 원칙은 COVER_LETTER_PROMPT에 반드시 내장
