"""Phase 3: 문항별 전략 자동 선택 모듈

자소서 작성 전 필수 단계 (Step 0-3)
- 문항 유형 분류 (Deterministic - 키워드 기반)
- 유형에 따른 작성 전략 자동 선택
- 전략별 구조 및 규칙 반환
"""

import re
from dataclasses import dataclass


# ── 문항 유형 분류 키워드 (Deterministic) ────────────────────────

QUESTION_TYPE_KEYWORDS = {
    "직무역량": [
        "직무역량", "지식기술", "전문역량", "기술역량", "보유역량",
        "직무 관련", "기술 경험", "역량을 발휘", "능력을 기술",
        "전문성", "직무수행", "업무 수행",
    ],
    "교육과목": [
        "이수과목", "교육", "학습", "수강", "전공", "교과목",
        "자격증", "수료", "훈련", "교육 경험",
    ],
    "프로젝트": [
        "프로젝트", "문제해결", "문제 해결", "도전", "성취",
        "어려움", "극복", "갈등", "실패", "성공 경험",
        "팀 프로젝트", "협업", "성과",
    ],
    "가치관": [
        "가치관", "성격", "장점", "단점", "장단점", "인성",
        "생활신조", "좌우명", "태도", "성장배경", "성장 과정",
    ],
    "지원동기": [
        "지원동기", "지원 동기", "왜 지원", "입사를 희망",
        "우리 회사", "왜 이 회사", "선택한 이유",
    ],
    "포부": [
        "입사 후", "포부", "계획", "비전", "목표",
        "기여", "향후", "5년 후", "10년 후",
    ],
}


@dataclass
class WritingStrategy:
    """문항별 작성 전략"""
    question: str
    question_type: str
    strategy_name: str
    structure: str
    key_rules: list[str]
    persona_direction: str  # 핵심 인물상 방향


# ── 전략 정의 ────────────────────────────────────────────────

STRATEGIES = {
    "직무역량": WritingStrategy(
        question="",
        question_type="직무역량",
        strategy_name="KKK+STAR 또는 STAR-F",
        structure="1K(결론): 핵심 역량 두괄식 → 2K(근거): STAR로 경험 → 3K(강조): 성장가능성 + 발휘방안",
        key_rules=[
            "경험 나열이 아니라 '경험 → 발휘방안' 연결",
            "결론에 반드시 지원 직무에서 어떻게 활용할지 미래형으로 작성",
            "S(상황) 2~3줄 이내, A(행동) 가장 상세, R(결과) 수치 필수",
        ],
        persona_direction="문제가 터지기 전에 미리 구조를 설계하고 개선하는 사람",
    ),
    "교육과목": WritingStrategy(
        question="",
        question_type="교육과목",
        strategy_name="학습→내용→산출물→활용",
        structure="학습 주제 → 핵심 내용 → 실제 수행 경험/산출물 → 직무 활용",
        key_rules=[
            "'얼마나 오래 했는가'보다 '무엇을 배웠고 무엇을 할 수 있는가'",
            "기간/시간은 핵심 학습 내용 이해에 필요할 때만 사용",
            "익힌 개념/기술이 직무의 어떤 업무에 연결되는지 명시",
            "교육 동기: '직무에서 필요해질 역량을 미리 준비했다'는 관점",
        ],
        persona_direction="미리 필요한 역량을 예측하고 선제적으로 학습하는 사람",
    ),
    "프로젝트": WritingStrategy(
        question="",
        question_type="프로젝트",
        strategy_name="STAR 또는 3C4P",
        structure="S(상황)→T(과제)→A(행동, 최대 분량)→R(결과, 정량 성과) → 배운 점",
        key_rules=[
            "A(행동)에 가장 많은 분량 할애",
            "문제를 분리/구조화하여 해결한 과정 강조",
            "'터진 뒤 고쳤다'가 아니라 '원인을 먼저 분리하고 재발 방지 구조를 설계했다'",
            "정량 성과 필수 (수치/지표)",
        ],
        persona_direction="원인을 먼저 분리하고 재발 방지 구조를 설계하는 사람",
    ),
    "가치관": WritingStrategy(
        question="",
        question_type="가치관",
        strategy_name="두괄식 + 스토리텔링",
        structure="두괄식(핵심 메시지) → 스토리텔링(에피소드) → 두괄식(직무 기여 연결)",
        key_rules=[
            "추상적 선언이 아니라 구체적 에피소드로 증명",
            "왜 중요하게 느꼈는지 → 무엇을 바꾸기로 판단 → 결과 → 태도로 남은 것",
            "'미리 움직여서 방지한 경험'을 우선 배치",
            "감정/생각 최소 1곳 포함 ('꽤 답답했고', '이대로는 안 되겠다 싶었다')",
        ],
        persona_direction="미리 문제를 예측하고 구조를 바꾸는 습관을 가진 사람",
    ),
    "지원동기": WritingStrategy(
        question="",
        question_type="지원동기",
        strategy_name="KKK (기업이해 → 접점 → 기여)",
        structure="1K: 기업의 고유한 가치/사업 → 2K: 내 경험과의 교차점 → 3K: 기여 의지",
        key_rules=[
            "'많은 회사 중 왜 이 회사인가'에 대한 명확한 답",
            "산업 → 회사의 위치 → 내가 하고 싶은 역할 (밀로 전략)",
            "Phase 1 리서치 결과의 connection_points 활용",
        ],
        persona_direction="미리 리스크를 정의하고 구조를 설계한 경험 → 이 회사 직무와 맞닿는 연결",
    ),
    "포부": WritingStrategy(
        question="",
        question_type="포부",
        strategy_name="단기→중기 목표",
        structure="단기(1~2년): 기존 시스템 학습 + 안정 운영 → 중기(3~5년): 선제적 개선 과제 기획",
        key_rules=[
            "구체적 직무 활동 + 성장 방향 제시",
            "지원 직무의 실제 업무 반영",
            "단기: 학습/안정 운영, 중기: 선제적 개선 기획",
        ],
        persona_direction="문제가 커지기 전에 개선 과제를 선제적으로 기획하는 사람",
    ),
}


class StrategySelector:
    """Phase 3: 문항 유형을 분류하고 작성 전략을 자동 선택합니다.

    이 모듈은 100% Deterministic입니다 (LLM 호출 없음).
    """

    def classify_question(self, question_text: str) -> str:
        """문항 텍스트를 분석하여 유형을 분류합니다.

        Returns:
            문항 유형 (직무역량, 교육과목, 프로젝트, 가치관, 지원동기, 포부)
        """
        question_lower = question_text.lower()
        scores = {}

        for q_type, keywords in QUESTION_TYPE_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in question_lower)
            scores[q_type] = score

        # 가장 높은 점수의 유형 반환
        best_type = max(scores, key=scores.get)

        # 점수가 0이면 기본값
        if scores[best_type] == 0:
            return "직무역량"  # 기본 전략

        return best_type

    def select_strategy(self, question_text: str) -> WritingStrategy:
        """문항에 맞는 작성 전략을 선택합니다."""
        q_type = self.classify_question(question_text)
        strategy = STRATEGIES[q_type]

        # 원본 질문 텍스트 포함
        return WritingStrategy(
            question=question_text,
            question_type=strategy.question_type,
            strategy_name=strategy.strategy_name,
            structure=strategy.structure,
            key_rules=strategy.key_rules,
            persona_direction=strategy.persona_direction,
        )

    def select_strategies_for_all(self, questions: list[str]) -> list[WritingStrategy]:
        """여러 문항에 대해 전략을 일괄 선택합니다."""
        return [self.select_strategy(q) for q in questions]

    def format_strategy_summary(self, strategies: list[WritingStrategy]) -> str:
        """전략 선택 결과를 보기 좋게 포맷합니다."""
        lines = ["## 문항별 전략 선택 결과\n"]
        for i, s in enumerate(strategies, 1):
            lines.append(f"### 문항 {i}: {s.question[:50]}...")
            lines.append(f"- **유형**: {s.question_type}")
            lines.append(f"- **전략**: {s.strategy_name}")
            lines.append(f"- **구조**: {s.structure}")
            lines.append(f"- **핵심 방향**: {s.persona_direction}")
            lines.append("")
        return "\n".join(lines)


if __name__ == "__main__":
    selector = StrategySelector()

    test_questions = [
        "직무와 관련하여 본인이 보유한 전문역량에 대해 기술해주세요.",
        "입사 후 회사에서 이루고 싶은 목표를 기술해주세요.",
        "팀 프로젝트에서 어려움을 극복한 경험을 기술해주세요.",
        "본인의 가치관과 그것이 형성된 계기를 기술해주세요.",
        "CJ올리브네트웍스에 지원한 동기를 기술해주세요.",
    ]

    strategies = selector.select_strategies_for_all(test_questions)
    print(selector.format_strategy_summary(strategies))
