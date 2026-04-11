import { Suspense } from "react";
import { getDeals, getDealCounts } from "@/lib/queries";
import DealCard from "@/components/DealCard";
import StatusFilter from "@/components/StatusFilter";
import Pagination from "@/components/Pagination";
import EmptyState from "@/components/EmptyState";
import type { Deal } from "@/lib/types";

const CATEGORY_LABELS: Record<string, string> = {
  electronics: "전자제품",
  fashion: "패션",
  beauty: "뷰티",
  food: "식품",
  sports: "스포츠",
  home: "홈/리빙",
};

function getCategoryLabel(category: string): string {
  return CATEGORY_LABELS[category] || category;
}

function groupByCategory(deals: Deal[]): Map<string, Deal[]> {
  const groups = new Map<string, Deal[]>();
  for (const deal of deals) {
    const list = groups.get(deal.category) || [];
    list.push(deal);
    groups.set(deal.category, list);
  }
  return groups;
}

interface PageProps {
  searchParams: Promise<{ status?: string; page?: string }>;
}

export default async function HomePage({ searchParams }: PageProps) {
  const params = await searchParams;
  const status = params.status || "published";
  const page = Math.max(1, parseInt(params.page || "1", 10));
  const limit = 30;

  let deals: Deal[], total: number, counts: { all: number; published: number; skipped: number };
  try {
    const result = getDeals(status, page, limit);
    deals = result.deals;
    total = result.total;
    counts = getDealCounts();
  } catch {
    deals = [];
    total = 0;
    counts = { all: 0, published: 0, skipped: 0 };
  }

  const grouped = groupByCategory(deals);

  return (
    <div className="space-y-6">
      {/* Title section */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-gray-900">
          Deal Feed
        </h1>
        <p className="mt-1 text-sm text-gray-500">
          Naver Shopping에서 감지된 가격 하락 딜
        </p>
      </div>

      {/* Filter */}
      <Suspense>
        <StatusFilter counts={counts} />
      </Suspense>

      {/* Deal grid grouped by category */}
      {deals.length === 0 ? (
        <EmptyState />
      ) : (
        <div className="space-y-8">
          {Array.from(grouped.entries()).map(([category, categoryDeals]) => (
            <section key={category}>
              <div className="mb-3 flex items-center gap-2">
                <h2 className="text-lg font-bold text-gray-900">
                  {getCategoryLabel(category)}
                </h2>
                <span className="inline-flex min-w-6 items-center justify-center rounded-full bg-gray-100 px-2 py-0.5 text-xs font-medium text-gray-600">
                  {categoryDeals.length}
                </span>
              </div>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {categoryDeals.map((deal) => (
                  <DealCard key={deal.id} deal={deal} />
                ))}
              </div>
            </section>
          ))}
        </div>
      )}

      {/* Pagination */}
      <Suspense>
        <Pagination total={total} page={page} limit={limit} />
      </Suspense>
    </div>
  );
}
