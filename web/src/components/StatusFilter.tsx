"use client";

import { useRouter, useSearchParams } from "next/navigation";

interface StatusFilterProps {
  counts: { all: number; published: number; skipped: number };
}

const TABS = [
  { key: "all", label: "전체" },
  { key: "published", label: "발행됨" },
  { key: "skipped", label: "건너뜀" },
] as const;

export default function StatusFilter({ counts }: StatusFilterProps) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const current = searchParams.get("status") || "published";

  function handleClick(status: string) {
    const params = new URLSearchParams(searchParams.toString());
    params.set("status", status);
    params.delete("page");
    router.push(`/?${params.toString()}`);
  }

  return (
    <div className="flex gap-2">
      {TABS.map((tab) => {
        const isActive = tab.key === current;
        const count = counts[tab.key];
        return (
          <button
            key={tab.key}
            onClick={() => handleClick(tab.key)}
            className={`inline-flex items-center gap-1.5 rounded-full px-4 py-2 text-sm font-medium transition-colors ${
              isActive
                ? "bg-gray-900 text-white shadow-sm"
                : "bg-gray-100 text-gray-600 hover:bg-gray-200"
            }`}
          >
            {tab.label}
            <span
              className={`inline-flex min-w-5 items-center justify-center rounded-full px-1.5 py-0.5 text-xs ${
                isActive
                  ? "bg-white/20 text-white"
                  : "bg-gray-200 text-gray-500"
              }`}
            >
              {count}
            </span>
          </button>
        );
      })}
    </div>
  );
}
