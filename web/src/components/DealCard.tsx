import Link from "next/link";
import type { Deal } from "@/lib/types";
import {
  formatKRW,
  formatDropPct,
  getDropColor,
  getReasonLabel,
  formatRelativeDate,
} from "@/lib/format";
import Badge from "./Badge";

interface DealCardProps {
  deal: Deal;
}

export default function DealCard({ deal }: DealCardProps) {
  const isPublished = deal.status === "published";

  return (
    <Link
      href={`/deals/${deal.id}`}
      className="group relative flex flex-col overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm transition-all hover:shadow-md hover:-translate-y-0.5"
    >
      {/* Drop badge */}
      <div className="flex items-start justify-between p-4 pb-2">
        <span
          className={`inline-flex items-center rounded-xl px-3 py-1.5 text-sm font-bold ${getDropColor(deal.drop_pct)}`}
        >
          {formatDropPct(deal.drop_pct)}
        </span>
        <span
          className={`h-2.5 w-2.5 rounded-full ${
            isPublished ? "bg-emerald-400" : "bg-gray-300"
          }`}
          title={isPublished ? "Published" : "Skipped"}
        />
      </div>

      {/* Content */}
      <div className="flex flex-1 flex-col px-4 pb-4">
        <h3 className="mb-2 line-clamp-2 text-sm font-semibold leading-snug text-gray-900 group-hover:text-emerald-700">
          {deal.title}
        </h3>

        <p className="mb-3 text-2xl font-bold tracking-tight text-gray-900">
          {formatKRW(deal.price)}
        </p>

        <div className="mt-auto flex flex-wrap items-center gap-2">
          <Badge label={deal.category} />
          <Badge
            label={getReasonLabel(deal.reason)}
            className={
              isPublished
                ? "bg-emerald-50 text-emerald-700"
                : "bg-amber-50 text-amber-700"
            }
          />
        </div>

        <p className="mt-3 text-xs text-gray-400">
          {formatRelativeDate(deal.captured_at)}
        </p>
      </div>
    </Link>
  );
}
