from dataclasses import asdict, is_dataclass
import json


class SQLiteRepository:
    def __init__(self, conn) -> None:
        self.conn = conn

    def save_product_snapshot(self, product) -> None:
        payload = self._normalize_product(product)
        self.conn.execute(
            """
            INSERT INTO products (provider_product_id, title, category, product_url)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(provider_product_id) DO UPDATE SET
                title = excluded.title,
                category = excluded.category,
                product_url = excluded.product_url
            """,
            (
                payload["product_id"],
                payload["title"],
                payload["category"],
                payload["product_url"],
            ),
        )
        product_row = self.conn.execute(
            "SELECT id FROM products WHERE provider_product_id = ?",
            (payload["product_id"],),
        ).fetchone()
        self.conn.execute(
            """
            INSERT INTO price_snapshots (product_id, current_price, raw_payload_json)
            VALUES (?, ?, ?)
            """,
            (product_row[0], payload["current_price"], json.dumps(payload, ensure_ascii=False)),
        )
        self.conn.commit()

    def recent_history(self, product_id: str, days: int) -> list[int]:
        rows = self.conn.execute(
            """
            SELECT ps.current_price
            FROM price_snapshots ps
            JOIN products p ON p.id = ps.product_id
            WHERE p.provider_product_id = ?
              AND ps.captured_at >= datetime('now', ? || ' days')
            ORDER BY ps.id ASC
            """,
            (product_id, -days),
        ).fetchall()
        return [row[0] for row in rows]

    def has_recent_better_deal(self, product_id: str, price: int, days: int) -> bool:
        row = self.conn.execute(
            """
            SELECT 1
            FROM detected_deals dd
            JOIN products p ON p.id = dd.product_id
            WHERE p.provider_product_id = ?
              AND dd.status = 'published'
              AND dd.price <= ?
              AND dd.captured_at >= datetime('now', ? || ' days')
            LIMIT 1
            """,
            (product_id, price, -days),
        ).fetchone()
        return row is not None

    def record_deal(self, product, result, status: str) -> None:
        payload = self._normalize_product(product)
        product_row = self.conn.execute(
            "SELECT id FROM products WHERE provider_product_id = ?",
            (payload["product_id"],),
        ).fetchone()
        latest_snapshot = self.conn.execute(
            """
            SELECT current_price
            FROM price_snapshots
            WHERE product_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (product_row[0],),
        ).fetchone()
        self.conn.execute(
            """
            INSERT INTO detected_deals (product_id, price, drop_pct, status, reason)
            VALUES (?, ?, ?, ?, ?)
            """,
            (product_row[0], latest_snapshot[0], result.drop_pct, status, result.reason),
        )
        self.conn.commit()

    def _normalize_product(self, product) -> dict:
        if isinstance(product, dict):
            return product
        if is_dataclass(product):
            return asdict(product)
        return {
            "product_id": product.product_id,
            "title": product.title,
            "category": product.category,
            "current_price": product.current_price,
            "product_url": product.product_url,
        }
