const krwFormatter = new Intl.NumberFormat("ko-KR");

export function formatKRW(price: number): string {
  return `${krwFormatter.format(price)}원`;
}

export function formatDropPct(pct: number): string {
  return `-${pct.toFixed(1)}%`;
}

export function getDropColor(pct: number): string {
  if (pct >= 30) return "bg-emerald-500 text-white";
  if (pct >= 20) return "bg-green-500 text-white";
  if (pct >= 10) return "bg-lime-500 text-white";
  return "bg-gray-400 text-white";
}

export function getDropTextColor(pct: number): string {
  if (pct >= 30) return "text-emerald-600";
  if (pct >= 20) return "text-green-600";
  if (pct >= 10) return "text-lime-600";
  return "text-gray-500";
}

const REASON_LABELS: Record<string, string> = {
  "new-drop": "가격 하락 감지",
  "insufficient-history": "이력 부족",
  "duplicate-deal": "중복 딜",
  "suspicious-inflation": "가격 조작 의심",
  "below-threshold": "임계치 미달",
};

export function getReasonLabel(reason: string): string {
  return REASON_LABELS[reason] || reason;
}

const STATUS_LABELS: Record<string, string> = {
  published: "발행됨",
  skipped: "건너뜀",
};

export function getStatusLabel(status: string): string {
  return STATUS_LABELS[status] || status;
}

export function formatRelativeDate(iso: string): string {
  const date = new Date(iso + "Z"); // SQLite CURRENT_TIMESTAMP is UTC
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMin = Math.floor(diffMs / 60000);
  const diffHour = Math.floor(diffMs / 3600000);
  const diffDay = Math.floor(diffMs / 86400000);

  if (diffMin < 1) return "방금 전";
  if (diffMin < 60) return `${diffMin}분 전`;
  if (diffHour < 24) return `${diffHour}시간 전`;
  if (diffDay < 7) return `${diffDay}일 전`;

  return date.toLocaleDateString("ko-KR", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}
