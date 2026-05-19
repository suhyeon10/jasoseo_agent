"use client";

const STEPS = [
  { id: 1, label: "입력", desc: "공고 & 회사 정보" },
  { id: 2, label: "분석", desc: "리서치 + JD 매핑" },
  { id: 3, label: "전략", desc: "문항별 전략 선택" },
  { id: 4, label: "생성", desc: "자소서 작성" },
  { id: 5, label: "검증", desc: "품질 검사" },
];

interface Props {
  currentStep: number;
}

export default function StepIndicator({ currentStep }: Props) {
  return (
    <div className="flex items-center justify-between mb-8">
      {STEPS.map((step, i) => {
        const isActive = step.id === currentStep;
        const isDone = step.id < currentStep;

        return (
          <div key={step.id} className="flex items-center flex-1 last:flex-none">
            {/* Circle + Label */}
            <div className="flex flex-col items-center">
              <div
                className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-semibold transition-all
                  ${isDone ? "bg-green-500 text-white" : ""}
                  ${isActive ? "bg-primary-600 text-white ring-4 ring-primary-100 animate-pulse-dot" : ""}
                  ${!isDone && !isActive ? "bg-gray-200 text-gray-400" : ""}
                `}
              >
                {isDone ? "\u2713" : step.id}
              </div>
              <span
                className={`text-xs mt-1.5 font-medium ${
                  isActive ? "text-primary-700" : isDone ? "text-green-600" : "text-gray-400"
                }`}
              >
                {step.label}
              </span>
              <span className="text-[10px] text-gray-400">{step.desc}</span>
            </div>

            {/* Connector line */}
            {i < STEPS.length - 1 && (
              <div
                className={`flex-1 h-0.5 mx-2 mt-[-18px] transition-all ${
                  step.id < currentStep ? "bg-green-400" : "bg-gray-200"
                }`}
              />
            )}
          </div>
        );
      })}
    </div>
  );
}
