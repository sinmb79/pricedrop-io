import { notFound } from "next/navigation";
import Link from "next/link";
import { getDealById, getPriceHistory } from "@/lib/queries";
import {
  formatKRW,
  formatDropPct,
  getDropColor,
  getDropTextColor,
  getReasonLabel,
  getStatusLabel,
  formatRelativeDate,
} from "@/lib/format";
import Badge from "@/components/Badge";

interface PageProps {
  params: Promise<{ id: string }>;
}

export default async function DealDetailPage({ params }: PageProps) {
  const { id } = await params;
  const dealId = parseInt(id, 10);
  if (isNaN(dealId)) notFound();

  let deal, history;
  try {
    deal = getDealById(dealId);
    if (!deal) notFound();
    history = getPriceHistory(deal.product_id);
  } catch {
    notFound();
  }

  const isPublished = deal.status === "published";

  return (
    <div className="space-y-6">
      {/* Back link */}
      <Link
        href="/"
        className="inline-flex items-center gap-1 text-sm text-gray-500 transition-colors hover:text-gray-900"
      >
        ← 딜 목록으로
      </Link>

      {/* Main card */}
      <div className="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">
        <div className="p-6">
          {/* Status row */}
          <div className="mb-4 flex flex-wrap items-center gap-3">
            <span
              className={`inline-flex items-center rounded-xl px-4 py-2 text-lg font-bold ${getDropColor(deal.drop_pct)}`}
            >
              {formatDropPct(deal.drop_pct)}
            </span>
            <Badge
              label={getStatusLabel(deal.status)}
              className={
                isPublished
                  ? "bg-emerald-50 text-emerald-700"
                  : "bg-gray-100 text-gray-600"
              }
            />
            <Badge label={deal.category} />
          </div>

          {/* Title */}
          <h1 className="mb-4 text-xl font-bold leading-tight text-gray-900">
            {deal.title}
          </h1>

          {/* Price */}
          <div className="mb-6">
            <p className={`text-3xl font-bold tracking-tight ${getDropTextColor(deal.drop_pct)}`}>
              {formatKRW(deal.price)}
            </p>
          </div>

          {/* Info grid */}
          <dl className="grid gap-4 border-t border-gray-100 pt-4 sm:grid-cols-2">
            <div>
              <dt className="text-xs font-medium text-gray-400">판정 사유</dt>
              <dd className="mt-1 text-sm font-semibold text-gray-900">
                {getReasonLabel(deal.reason)}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-gray-400">감지 시각</dt>
              <dd className="mt-1 text-sm text-gray-700">
                {formatRelativeDate(deal.captured_at)}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-gray-400">카테고리</dt>
              <dd className="mt-1 text-sm text-gray-700">{deal.category}</dd>
            </div>
            <div>
              <dt className="text-xs font-medium text-gray-400">상태</dt>
              <dd className="mt-1 flex items-center gap-2 text-sm text-gray-700">
                <span
                  className={`h-2 w-2 rounded-full ${
                    isPublished ? "bg-emerald-400" : "bg-gray-300"
                  }`}
                />
                {getStatusLabel(deal.status)}
              </dd>
            </div>
          </dl>

          {/* Naver link */}
          <div className="mt-6">
            <a
              href={deal.product_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 rounded-xl bg-green-500 px-5 py-3 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-green-600"
            >
              Naver에서 보기 ↗
            </a>
          </div>
        </div>
      </div>

      {/* Price history */}
      {history.length > 0 && (
        <div className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-bold text-gray-900">
            가격 이력 (최근 {history.length}건)
          </h2>
          <div className="space-y-2">
            {history.map((snap) => (
              <div
                key={snap.id}
                className="flex items-center justify-between rounded-lg bg-gray-50 px-4 py-2.5"
              >
                <span className="text-sm text-gray-500">
                  {formatRelativeDate(snap.captured_at)}
                </span>
                <span className="text-sm font-semibold text-gray-900">
                  {formatKRW(snap.current_price)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
