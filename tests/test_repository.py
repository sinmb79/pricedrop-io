import sqlite3


def test_create_schema_creates_required_tables() -> None:
    from pricedrop.db.schema import create_schema

    conn = sqlite3.connect(":memory:")
    create_schema(conn)

    tables = {
        row[0]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
    }

    assert {"products", "price_snapshots", "detected_deals"} <= tables


def test_repository_upserts_product_and_snapshot() -> None:
    from pricedrop.db.repository import SQLiteRepository
    from pricedrop.db.schema import create_schema

    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    repository = SQLiteRepository(conn)

    product = {
        "product_id": "naver-1",
        "title": "Gaming Mouse",
        "category": "electronics",
        "current_price": 79000,
        "product_url": "https://example.com/naver-1",
    }

    repository.save_product_snapshot(product)
    repository.save_product_snapshot({**product, "current_price": 76000})

    saved_product = conn.execute(
        "SELECT provider_product_id, title, category, product_url FROM products"
    ).fetchone()
    snapshot_prices = [
        row[0]
        for row in conn.execute(
            "SELECT current_price FROM price_snapshots ORDER BY id ASC"
        ).fetchall()
    ]

    assert saved_product == (
        "naver-1",
        "Gaming Mouse",
        "electronics",
        "https://example.com/naver-1",
    )
    assert snapshot_prices == [79000, 76000]


def test_repository_returns_recent_history_and_duplicate_check() -> None:
    from pricedrop.db.repository import SQLiteRepository
    from pricedrop.db.schema import create_schema

    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    repository = SQLiteRepository(conn)

    product = {
        "product_id": "naver-1",
        "title": "Gaming Mouse",
        "category": "electronics",
        "current_price": 79000,
        "product_url": "https://example.com/naver-1",
    }
    repository.save_product_snapshot(product)
    repository.save_product_snapshot({**product, "current_price": 76000})
    repository.record_deal(
        product,
        type("Result", (), {"drop_pct": 22.0, "reason": "new-low"})(),
        status="published",
    )

    assert repository.recent_history("naver-1", days=30) == [79000, 76000]
    assert repository.has_recent_better_deal("naver-1", price=76000, days=14) is True
