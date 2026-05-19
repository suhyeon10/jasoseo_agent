"use client";

interface Props {
  title: string;
  children: React.ReactNode;
  variant?: "default" | "success" | "warning";
}

export default function ResultCard({ title, children, variant = "default" }: Props) {
  const border =
    variant === "success"
      ? "border-green-200 bg-green-50"
      : variant === "warning"
        ? "border-yellow-200 bg-yellow-50"
        : "border-gray-200 bg-white";

  return (
    <div className={`rounded-xl border p-5 ${border} mb-4`}>
      <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
        {title}
      </h3>
      <div className="text-sm leading-relaxed text-gray-800">{children}</div>
    </div>
  );
}
