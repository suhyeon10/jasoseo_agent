/**
 * FastAPI 백엔드 호출 래퍼
 *
 * next.config.js의 rewrite 규칙에 의해
 * /api/* → http://localhost:8000/api/* 로 프록시됨
 */

const BASE = "/api";

async function request<T>(
  path: string,
  body?: unknown
): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: body ? "POST" : "GET",
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `API Error ${res.status}`);
  }

  return res.json();
}

/* ── Phase 1: 회사/산업 리서치 ─────────────────── */
export function researchCompany(companyName: string, position: string) {
  return request<{ phase: number; data: Record<string, unknown> }>(
    "/research",
    { company_name: companyName, position }
  );
}

/* ── Phase 2a: 채용공고 분석 ───────────────────── */
export function analyzeJob(params: { url?: string; text?: string }) {
  return request<{ phase: string; data: Record<string, unknown> }>(
    "/job/analyze",
    params
  );
}

/* ── Phase 2b: JD 역량 매핑 ────────────────────── */
export function mapJD(jobAnalysis: Record<string, unknown>) {
  return request<{
    phase: string;
    data: Record<string, unknown>;
    summary: Record<string, unknown>;
  }>("/job/map", jobAnalysis);
}

/* ── Phase 3: 전략 선택 ───────────────────────── */
export function selectStrategy(questions: string[]) {
  return request<{
    phase: number;
    data: Array<{
      question: string;
      type: string;
      strategy: string;
      structure: string[];
      rules: string[];
      persona: string;
    }>;
  }>("/strategy", questions);
}

/* ── Phase 4: 통합 생성 (원스텝) ──────────────── */
export interface GenerateInput {
  job_url?: string;
  job_text?: string;
  company_name: string;
  position: string;
  questions: string[];
  char_limit?: number;
}

export interface GenerateResult {
  cover_letter: string;
  company_research: Record<string, unknown>;
  job_analysis: Record<string, unknown>;
  jd_mapping: Record<string, unknown>;
  strategies: Array<{ question: string; type: string; strategy: string }>;
}

export function generateCoverLetter(input: GenerateInput) {
  return request<GenerateResult>("/generate", input);
}

/* ── Phase 5: 검증 ────────────────────────────── */
export function validateCoverLetter(
  coverLetter: string,
  jdKeywords: string[] = [],
  charLimits: [number, number] = [300, 700]
) {
  return request<{
    phase: number;
    passed: boolean;
    score: number;
    report: string;
    suggestions: string[];
  }>("/validate", {
    cover_letter: coverLetter,
    jd_keywords: jdKeywords,
    char_limits: charLimits,
  });
}

/* ── 프로필 관리 ──────────────────────────────── */
export function buildProfile(profileDir?: string) {
  return request<{ message: string }>("/profile/build", profileDir ? { profile_dir: profileDir } : {});
}

export function getProfileStatus() {
  return request<{ loaded: boolean }>("/profile/status");
}

/* ── 헬스체크 ─────────────────────────────────── */
export function healthCheck() {
  return request<{ status: string; version: string }>("/health");
}
