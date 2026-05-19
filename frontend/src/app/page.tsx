"use client";

import { useState } from "react";
import StepIndicator from "@/components/StepIndicator";
import ResultCard from "@/components/ResultCard";
import { generateCoverLetter, validateCoverLetter, type GenerateResult } from "@/lib/api";

type Phase = "input" | "generating" | "result" | "validating" | "validated";

export default function Home() {
  /* ── Form State ─────────────────────────────── */
  const [companyName, setCompanyName] = useState("");
  const [position, setPosition] = useState("");
  const [jobUrl, setJobUrl] = useState("");
  const [jobText, setJobText] = useState("");
  const [questions, setQuestions] = useState<string[]>([""]);
  const [charLimit, setCharLimit] = useState(500);

  /* ── Pipeline State ─────────────────────────── */
  const [phase, setPhase] = useState<Phase>("input");
  const [result, setResult] = useState<GenerateResult | null>(null);
  const [validation, setValidation] = useState<{
    passed: boolean;
    score: number;
    report: string;
    suggestions: string[];
  } | null>(null);
  const [error, setError] = useState("");

  const currentStep =
    phase === "input" ? 1
      : phase === "generating" ? 2
        : phase === "result" ? 4
          : phase === "validating" ? 5
            : 5;

  /* ── 문항 관리 ──────────────────────────────── */
  const addQuestion = () => setQuestions((q) => [...q, ""]);
  const updateQuestion = (i: number, val: string) =>
    setQuestions((q) => q.map((v, idx) => (idx === i ? val : v)));
  const removeQuestion = (i: number) =>
    setQuestions((q) => q.filter((_, idx) => idx !== i));

  /* ── 생성 실행 ──────────────────────────────── */
  const handleGenerate = async () => {
    setError("");
    setPhase("generating");

    try {
      const res = await generateCoverLetter({
        job_url: jobUrl || undefined,
        job_text: jobText || undefined,
        company_name: companyName,
        position,
        questions: questions.filter((q) => q.trim()),
        char_limit: charLimit,
      });
      setResult(res);
      setPhase("result");
    } catch (e) {
      setError(e instanceof Error ? e.message : "생성 중 오류 발생");
      setPhase("input");
    }
  };

  /* ── 검증 실행 ──────────────────────────────── */
  const handleValidate = async () => {
    if (!result) return;
    setPhase("validating");

    try {
      const res = await validateCoverLetter(result.cover_letter);
      setValidation(res);
      setPhase("validated");
    } catch (e) {
      setError(e instanceof Error ? e.message : "검증 중 오류 발생");
      setPhase("result");
    }
  };

  /* ── 복사 ───────────────────────────────────── */
  const handleCopy = () => {
    if (result?.cover_letter) {
      navigator.clipboard.writeText(result.cover_letter);
    }
  };

  const canGenerate =
    companyName.trim() &&
    position.trim() &&
    questions.some((q) => q.trim()) &&
    (jobUrl.trim() || jobText.trim());

  return (
    <div>
      <StepIndicator currentStep={currentStep} />

      {/* ── Error Banner ───────────────────────── */}
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
          {error}
          <button
            className="ml-3 underline"
            onClick={() => setError("")}
          >
            닫기
          </button>
        </div>
      )}

      {/* ── Step 1: 입력 폼 ────────────────────── */}
      {(phase === "input" || phase === "generating") && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Left: 기본 정보 */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="text-lg font-semibold mb-4">기본 정보</h2>

            <label className="block text-sm font-medium text-gray-700 mb-1">
              회사명 *
            </label>
            <input
              type="text"
              className="w-full border rounded-lg px-3 py-2 mb-4 text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
              placeholder="예: CJ올리브네트웍스"
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              disabled={phase === "generating"}
            />

            <label className="block text-sm font-medium text-gray-700 mb-1">
              지원 직무 *
            </label>
            <input
              type="text"
              className="w-full border rounded-lg px-3 py-2 mb-4 text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
              placeholder="예: AI 엔지니어"
              value={position}
              onChange={(e) => setPosition(e.target.value)}
              disabled={phase === "generating"}
            />

            <label className="block text-sm font-medium text-gray-700 mb-1">
              글자수 제한
            </label>
            <input
              type="number"
              className="w-full border rounded-lg px-3 py-2 mb-4 text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
              value={charLimit}
              onChange={(e) => setCharLimit(Number(e.target.value))}
              disabled={phase === "generating"}
            />

            <label className="block text-sm font-medium text-gray-700 mb-1">
              채용공고 URL
            </label>
            <input
              type="url"
              className="w-full border rounded-lg px-3 py-2 mb-4 text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
              placeholder="https://..."
              value={jobUrl}
              onChange={(e) => setJobUrl(e.target.value)}
              disabled={phase === "generating"}
            />

            <label className="block text-sm font-medium text-gray-700 mb-1">
              또는 공고 텍스트 직접 입력
            </label>
            <textarea
              className="w-full border rounded-lg px-3 py-2 text-sm h-28 resize-y focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
              placeholder="채용공고 전문을 붙여넣기..."
              value={jobText}
              onChange={(e) => setJobText(e.target.value)}
              disabled={phase === "generating"}
            />
          </div>

          {/* Right: 문항 입력 */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">자소서 문항</h2>
              <button
                className="text-sm text-primary-600 hover:text-primary-800 font-medium"
                onClick={addQuestion}
                disabled={phase === "generating"}
              >
                + 문항 추가
              </button>
            </div>

            {questions.map((q, i) => (
              <div key={i} className="flex gap-2 mb-3">
                <span className="text-sm text-gray-400 mt-2 w-6 shrink-0">
                  {i + 1}.
                </span>
                <textarea
                  className="flex-1 border rounded-lg px-3 py-2 text-sm h-20 resize-y focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
                  placeholder={`문항 ${i + 1}: 예) 지원동기와 입사 후 포부를 기술하세요.`}
                  value={q}
                  onChange={(e) => updateQuestion(i, e.target.value)}
                  disabled={phase === "generating"}
                />
                {questions.length > 1 && (
                  <button
                    className="text-gray-300 hover:text-red-400 text-lg mt-1"
                    onClick={() => removeQuestion(i)}
                    disabled={phase === "generating"}
                  >
                    &times;
                  </button>
                )}
              </div>
            ))}

            {/* Generate Button */}
            <button
              className={`w-full mt-6 py-3 rounded-lg text-white font-semibold text-sm transition-all
                ${canGenerate && phase !== "generating"
                  ? "bg-primary-600 hover:bg-primary-700 cursor-pointer"
                  : "bg-gray-300 cursor-not-allowed"
                }
              `}
              onClick={handleGenerate}
              disabled={!canGenerate || phase === "generating"}
            >
              {phase === "generating" ? (
                <span className="flex items-center justify-center gap-2">
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  AI가 자소서를 생성하고 있습니다...
                </span>
              ) : (
                "자소서 생성하기"
              )}
            </button>
          </div>
        </div>
      )}

      {/* ── Step 4: 결과 ───────────────────────── */}
      {(phase === "result" || phase === "validating" || phase === "validated") && result && (
        <div className="space-y-4">
          {/* 자소서 본문 */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">생성된 자소서</h2>
              <div className="flex gap-2">
                <button
                  className="text-sm px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-lg transition"
                  onClick={handleCopy}
                >
                  복사
                </button>
                <button
                  className={`text-sm px-3 py-1.5 rounded-lg transition font-medium ${
                    phase === "validating"
                      ? "bg-gray-200 cursor-not-allowed"
                      : "bg-green-50 text-green-700 hover:bg-green-100"
                  }`}
                  onClick={handleValidate}
                  disabled={phase === "validating"}
                >
                  {phase === "validating" ? "검증 중..." : "품질 검증"}
                </button>
              </div>
            </div>

            <div className="prose-output whitespace-pre-wrap text-sm leading-relaxed bg-gray-50 rounded-lg p-4 border">
              {result.cover_letter}
            </div>

            <div className="mt-3 text-xs text-gray-400 text-right">
              {result.cover_letter.length}자
            </div>
          </div>

          {/* 분석 요약 */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <ResultCard title="회사 리서치">
              <pre className="text-xs overflow-auto max-h-48">
                {JSON.stringify(result.company_research, null, 2)}
              </pre>
            </ResultCard>

            <ResultCard title="전략 매핑">
              {result.strategies.map((s, i) => (
                <div key={i} className="mb-2">
                  <span className="inline-block bg-primary-100 text-primary-700 text-xs px-2 py-0.5 rounded mr-2">
                    {s.type}
                  </span>
                  <span className="text-xs text-gray-600">{s.strategy}</span>
                  <p className="text-xs text-gray-400 mt-0.5 truncate">
                    {s.question}
                  </p>
                </div>
              ))}
            </ResultCard>
          </div>

          {/* 검증 결과 */}
          {validation && (
            <ResultCard
              title="품질 검증 결과"
              variant={validation.passed ? "success" : "warning"}
            >
              <div className="flex items-center gap-4 mb-3">
                <span
                  className={`text-2xl font-bold ${
                    validation.passed ? "text-green-600" : "text-yellow-600"
                  }`}
                >
                  {validation.score}점
                </span>
                <span
                  className={`text-sm font-medium px-2 py-1 rounded ${
                    validation.passed
                      ? "bg-green-100 text-green-700"
                      : "bg-yellow-100 text-yellow-700"
                  }`}
                >
                  {validation.passed ? "PASS" : "NEEDS IMPROVEMENT"}
                </span>
              </div>

              {validation.suggestions.length > 0 && (
                <div className="mt-2">
                  <p className="text-xs font-semibold text-gray-500 mb-1">
                    개선 제안:
                  </p>
                  <ul className="text-xs text-gray-600 space-y-1">
                    {validation.suggestions.map((s, i) => (
                      <li key={i}>- {s}</li>
                    ))}
                  </ul>
                </div>
              )}

              <details className="mt-3">
                <summary className="text-xs text-gray-400 cursor-pointer hover:text-gray-600">
                  상세 리포트
                </summary>
                <pre className="text-xs mt-2 whitespace-pre-wrap">
                  {validation.report}
                </pre>
              </details>
            </ResultCard>
          )}

          {/* 다시 하기 */}
          <div className="text-center">
            <button
              className="text-sm text-gray-500 hover:text-gray-700 underline"
              onClick={() => {
                setPhase("input");
                setResult(null);
                setValidation(null);
              }}
            >
              새로 작성하기
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
