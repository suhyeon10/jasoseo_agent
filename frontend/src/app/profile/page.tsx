"use client";

import { useState, useEffect } from "react";
import { getProfileStatus, buildProfile, healthCheck } from "@/lib/api";

export default function ProfilePage() {
  const [profileLoaded, setProfileLoaded] = useState<boolean | null>(null);
  const [apiOnline, setApiOnline] = useState<boolean | null>(null);
  const [building, setBuilding] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    healthCheck()
      .then(() => setApiOnline(true))
      .catch(() => setApiOnline(false));

    getProfileStatus()
      .then((res) => setProfileLoaded(res.loaded))
      .catch(() => setProfileLoaded(false));
  }, []);

  const handleBuild = async () => {
    setBuilding(true);
    setMessage("");
    try {
      const res = await buildProfile();
      setMessage(res.message);
      setProfileLoaded(true);
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "빌드 실패");
    } finally {
      setBuilding(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">프로필 관리</h1>

      {/* API 상태 */}
      <div className="bg-white rounded-xl border border-gray-200 p-5 mb-4">
        <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
          시스템 상태
        </h2>
        <div className="space-y-2 text-sm">
          <div className="flex items-center gap-2">
            <span
              className={`w-2.5 h-2.5 rounded-full ${
                apiOnline === null
                  ? "bg-gray-300"
                  : apiOnline
                    ? "bg-green-500"
                    : "bg-red-500"
              }`}
            />
            <span>
              FastAPI 백엔드:{" "}
              {apiOnline === null ? "확인 중..." : apiOnline ? "온라인" : "오프라인"}
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span
              className={`w-2.5 h-2.5 rounded-full ${
                profileLoaded === null
                  ? "bg-gray-300"
                  : profileLoaded
                    ? "bg-green-500"
                    : "bg-yellow-500"
              }`}
            />
            <span>
              벡터DB 프로필:{" "}
              {profileLoaded === null
                ? "확인 중..."
                : profileLoaded
                  ? "로드됨"
                  : "미구축"}
            </span>
          </div>
        </div>
      </div>

      {/* 프로필 빌드 */}
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
          프로필 벡터DB 구축
        </h2>
        <p className="text-sm text-gray-600 mb-4">
          <code className="bg-gray-100 px-1.5 py-0.5 rounded text-xs">
            data/my_profile/
          </code>{" "}
          폴더에 있는 경험 블록, 이력서 등을 벡터DB로 구축합니다.
          이 작업은 자소서 생성 전에 반드시 필요합니다.
        </p>

        <button
          className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
            building
              ? "bg-gray-200 cursor-not-allowed"
              : "bg-primary-600 text-white hover:bg-primary-700"
          }`}
          onClick={handleBuild}
          disabled={building}
        >
          {building ? "구축 중..." : "벡터DB 구축하기"}
        </button>

        {message && (
          <p className="mt-3 text-sm text-green-700 bg-green-50 p-2 rounded">
            {message}
          </p>
        )}
      </div>
    </div>
  );
}
