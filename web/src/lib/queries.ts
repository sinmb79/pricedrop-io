import { getDb } from "./db";
import type { Deal, DealsResponse, PriceSnapshot } from "./types";

export function getDeals(
  status: string = "published",
  page: number = 1,
  limit: number = 20
): DealsResponse {
  const db = getDb();
  const offset = (page - 1) * limit;

  const whereClause = status === "all" ? "" : "WHERE dd.status = ?";
  const params = status === "all" ? [] : [status];

  const countRow = db
    .prepare(
      `SELECT COUNT(*) as cnt FROM detected_deals dd ${whereClause}`
    )
    .get(...(params.length ? [params[0]] : [])) as { cnt: number } | undefined;
  const total = countRow?.cnt ?? 0;

  const deals = db
    .prepare(
      `SELECT
        dd.id, dd.product_id, dd.captured_at, dd.price, dd.drop_pct,
        dd.status, dd.reason,
        p.title, p.category, p.product_url, p.provider_product_id
      FROM detected_deals dd
      JOIN products p ON p.id = dd.product_id
      ${whereClause}
      ORDER BY dd.captured_at DESC
      LIMIT ? OFFSET ?`
    )
    .all(...params, limit, offset) as Deal[];

  return { deals, total, page, limit };
}

export function getDealById(id: number): Deal | undefined {
  const db = getDb();
  return db
    .prepare(
      `SELECT
        dd.id, dd.product_id, dd.captured_at, dd.price, dd.drop_pct,
        dd.status, dd.reason,
        p.title, p.category, p.product_url, p.provider_product_id
      FROM detected_deals dd
      JOIN products p ON p.id = dd.product_id
      WHERE dd.id = ?`
    )
    .get(id) as Deal | undefined;
}

export function getPriceHistory(productId: number): PriceSnapshot[] {
  const db = getDb();
  return db
    .prepare(
      `SELECT id, captured_at, current_price
      FROM price_snapshots
      WHERE product_id = ?
      ORDER BY captured_at DESC
      LIMIT 30`
    )
    .all(productId) as PriceSnapshot[];
}

export function getDealCounts(): { all: number; published: number; skipped: number } {
  const db = getDb();
  const row = db
    .prepare(
      `SELECT
        COUNT(*) as all_count,
        SUM(CASE WHEN status = 'published' THEN 1 ELSE 0 END) as published,
        SUM(CASE WHEN status = 'skipped' THEN 1 ELSE 0 END) as skipped
      FROM detected_deals`
    )
    .get() as { all_count: number; published: number; skipped: number } | undefined;
  return {
    all: row?.all_count ?? 0,
    published: row?.published ?? 0,
    skipped: row?.skipped ?? 0,
  };
}
