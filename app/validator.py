"""Phase 5: 품질 검증 모듈 (Quality Gate)

Deterministic 체크 + LLM 체크를 조합하여 자소서 품질을 검증합니다.
- 글자수, 시제, 중간점, 연속 종결 → 정규식/패턴 매칭 (Deterministic)
- AI 유사성, 역량 커버리지, 감정 부재 → LLM 검증
"""

import os
import re
import json
from dataclasses import dataclass, field
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage

load_dotenv()


@dataclass
class ValidationResult:
    """검증 결과"""
    passed: bool
    score: int  # 0~100
    deterministic_checks: list[dict] = field(default_factory=list)
    llm_checks: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)


LLM_VALIDATION_PROMPT = """
아래 자기소개서를 검토하고, 다음 7가지 AI 유사성 패턴 + 품질 기준을 점검하세요.

## 자소서
{cover_letter}

## JD 역량 키워드
{jd_keywords}

## 점검 항목 (JSON으로 출력)

### AI 유사성 패턴 (각 항목 pass/fail)
1. contrast_pattern: "~이 아니라 ~" 대조 구문 — 문항당 2회 이상이면 fail
2. axis_pattern: "N개 축으로 나눠 접근" — 전체에서 1회 초과면 fail
3. closing_repetition: 마무리 표현 반복 — "기여하겠습니다"가 여러 문항 반복이면 fail
4. tone_uniformity: 문항 간 톤 균일성 — 모두 같은 리듬이면 fail
5. emotion_absence: 감정/생각 부재 — 각 문항에 최소 1곳 있어야 pass

### 품질 기준
6. jd_coverage: JD 역량 키워드가 경험으로 자연스럽게 반영되었는가 (0~100%)
7. future_connection: 각 문항에 발휘방안/미래 연결이 포함되었는가
8. experience_flow: 경험이 나열이 아니라 흐름으로 연결되었는가
9. judgment_process: 판단 과정("왜 선택했는지")이 드러나는가
10. quantitative_results: 수치/지표가 포함되었는가

## 출력 형식
{{
  "ai_similarity_score": 0~100 (낮을수록 AI스럽지 않음 = 좋음),
  "quality_score": 0~100,
  "checks": [
    {{ "name": "항목명", "status": "pass|fail|warn", "detail": "설명" }}
  ],
  "improvement_suggestions": ["개선 제안 1", "개선 제안 2", ...]
}}
"""


class Validator:
    """Phase 5: 자소서 품질을 검증합니다."""

    def __init__(self):
        self.llm = ChatAnthropic(
            model=os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
            temperature=0,
        )

    # ── Deterministic 체크들 ────────────────────────────────

    def check_char_count(self, text: str, min_chars: int = 300, max_chars: int = 700) -> dict:
        """글자수 범위 체크"""
        count = len(text.replace(" ", "").replace("\n", ""))
        passed = min_chars <= count <= max_chars
        return {
            "name": "글자수",
            "status": "pass" if passed else "fail",
            "detail": f"{count}자 (범위: {min_chars}~{max_chars}자)",
        }

    def check_middle_dot(self, text: str) -> dict:
        """중간점(·) 사용 체크"""
        count = text.count("·")
        return {
            "name": "중간점(·) 제거",
            "status": "pass" if count == 0 else "fail",
            "detail": f"중간점 {count}개 발견" if count > 0 else "중간점 없음",
        }

    def check_consecutive_endings(self, text: str) -> dict:
        """~했습니다 연속 종결 체크 (4문장 이상 연속 금지)"""
        sentences = re.split(r'[.!?]\s*', text)
        consecutive = 0
        max_consecutive = 0

        for sentence in sentences:
            if re.search(r'했습니다|됐습니다|였습니다|입니다|습니다', sentence):
                consecutive += 1
                max_consecutive = max(max_consecutive, consecutive)
            else:
                consecutive = 0

        passed = max_consecutive < 4
        return {
            "name": "종결어미 변주",
            "status": "pass" if passed else "fail",
            "detail": f"최대 {max_consecutive}문장 연속 '~습니다' 종결"
                      + (" → 변주 필요" if not passed else ""),
        }

    def check_tense_rules(self, text: str) -> dict:
        """시제 규칙 간단 체크 (경험=과거, 포부=미래)"""
        has_past = bool(re.search(r'했습니다|했고|했으며|했던|했는데', text))
        has_future = bool(re.search(r'하겠습니다|할 것입니다|해나가겠|기여하겠', text))

        return {
            "name": "시제 사용",
            "status": "pass" if has_past else "warn",
            "detail": f"과거형: {'✅' if has_past else '❌'}, 미래형: {'✅' if has_future else '❌'}",
        }

    def check_contrast_pattern(self, text: str) -> dict:
        """'~이 아니라 ~' 대조 구문 과다 사용 체크"""
        pattern = re.compile(r'이\s*아니라|가\s*아니라|은\s*아니라|는\s*아니라')
        matches = pattern.findall(text)
        # 문항 단위로 2회 이상이면 경고
        passed = len(matches) < 3  # 전체 기준 완화
        return {
            "name": "대조 구문 과다",
            "status": "pass" if passed else "warn",
            "detail": f"'~이 아니라' 패턴 {len(matches)}회 사용",
        }

    def check_axis_pattern(self, text: str) -> dict:
        """'N개 축으로 나눠 접근' 패턴 체크"""
        pattern = re.compile(r'\d+개\s*(축|방향|관점|측면)으로\s*(나눠|나누어|분류)')
        matches = pattern.findall(text)
        passed = len(matches) <= 1
        return {
            "name": "'N개 축' 패턴",
            "status": "pass" if passed else "warn",
            "detail": f"패턴 {len(matches)}회 사용 (전체 1회만 허용)",
        }

    # ── 전체 검증 실행 ────────────────────────────────────

    def validate(
        self,
        cover_letter: str,
        jd_keywords: list[str] | None = None,
        char_limits: tuple[int, int] = (300, 700),
    ) -> ValidationResult:
        """Deterministic + LLM 검증을 모두 수행합니다."""

        # 1. Deterministic 체크
        det_checks = [
            self.check_char_count(cover_letter, *char_limits),
            self.check_middle_dot(cover_letter),
            self.check_consecutive_endings(cover_letter),
            self.check_tense_rules(cover_letter),
            self.check_contrast_pattern(cover_letter),
            self.check_axis_pattern(cover_letter),
        ]

        # 2. LLM 체크
        llm_result = self._run_llm_validation(cover_letter, jd_keywords or [])

        # 3. 결과 종합
        det_failures = sum(1 for c in det_checks if c["status"] == "fail")
        det_warnings = sum(1 for c in det_checks if c["status"] == "warn")

        quality_score = llm_result.get("quality_score", 70)
        ai_score = llm_result.get("ai_similarity_score", 50)

        # 점수 조정
        final_score = quality_score - (det_failures * 10) - (det_warnings * 3)
        final_score = max(0, min(100, final_score))

        return ValidationResult(
            passed=final_score >= 70 and ai_score <= 40,
            score=final_score,
            deterministic_checks=det_checks,
            llm_checks=llm_result.get("checks", []),
            warnings=[c["detail"] for c in det_checks if c["status"] in ("fail", "warn")],
            suggestions=llm_result.get("improvement_suggestions", []),
        )

    def _run_llm_validation(self, cover_letter: str, jd_keywords: list[str]) -> dict:
        """LLM 기반 검증"""
        prompt = LLM_VALIDATION_PROMPT.format(
            cover_letter=cover_letter,
            jd_keywords=", ".join(jd_keywords),
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])

        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            return json.loads(content.strip())
        except (json.JSONDecodeError, IndexError):
            return {"quality_score": 60, "ai_similarity_score": 50, "checks": [], "improvement_suggestions": []}

    def format_report(self, result: ValidationResult) -> str:
        """검증 결과를 보기 좋게 포맷합니다."""
        lines = []
        lines.append(f"## 자소서 품질 검증 결과")
        lines.append(f"**총점**: {result.score}/100 {'✅ PASS' if result.passed else '❌ NEEDS WORK'}")
        lines.append("")

        lines.append("### ⚙️ Deterministic 체크")
        for check in result.deterministic_checks:
            icon = {"pass": "✅", "fail": "❌", "warn": "⚠️"}[check["status"]]
            lines.append(f"- {icon} {check['name']}: {check['detail']}")

        lines.append("")
        lines.append("### 🧠 LLM 체크")
        for check in result.llm_checks:
            icon = {"pass": "✅", "fail": "❌", "warn": "⚠️"}.get(check.get("status"), "ℹ️")
            lines.append(f"- {icon} {check.get('name', '')}: {check.get('detail', '')}")

        if result.suggestions:
            lines.append("")
            lines.append("### 💡 개선 제안")
            for i, suggestion in enumerate(result.suggestions, 1):
                lines.append(f"{i}. {suggestion}")

        return "\n".join(lines)
