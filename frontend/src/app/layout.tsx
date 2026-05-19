import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "자소서 에이전트 | AI 맞춤 자기소개서",
  description: "채용공고 분석 → 맞춤 자소서 자동 생성 AI Agent",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ko">
      <body className="min-h-screen bg-gray-50">
        {/* Top Nav */}
        <header className="border-b bg-white sticky top-0 z-50">
          <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-xl font-bold text-primary-600">
                자소서 에이전트
              </span>
              <span className="text-xs bg-primary-100 text-primary-700 px-2 py-0.5 rounded-full font-medium">
                v2.0
              </span>
            </div>
            <nav className="flex gap-4 text-sm text-gray-500">
              <a href="/" className="hover:text-gray-900 transition">
                생성
              </a>
              <a href="/history" className="hover:text-gray-900 transition">
                히스토리
              </a>
              <a href="/profile" className="hover:text-gray-900 transition">
                프로필
              </a>
            </nav>
          </div>
        </header>

        <main className="max-w-5xl mx-auto px-4 py-8">{children}</main>
      </body>
    </html>
  );
}
