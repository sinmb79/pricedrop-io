from dataclasses import dataclass
import sqlite3


@dataclass
class FakeProduct:
    product_id: str
    title: str
    category: str
    current_price: int
    product_url: str


class FakeProvider:
    def fetch_products(self, category: str, limit: int) -> list[FakeProduct]:
        return [
            FakeProduct(
                product_id="naver-1",
                title="Gaming Mouse",
                category=category,
                current_price=79000,
                product_url="https://example.com/products/naver-1",
            )
        ]


class FakeRepository:
    def __init__(self) -> None:
        self.saved = []
        self.marked = []

    def save_product_snapshot(self, product: FakeProduct) -> None:
        self.saved.append(product)

    def recent_history(self, product_id: str, days: int) -> list[int]:
        return [99000, 97000, 95000, 93000]

    def has_recent_better_deal(self, product_id: str, price: int, days: int) -> bool:
        return False

    def record_deal(self, product: FakeProduct, result, status: str) -> None:
        self.marked.append((product.product_id, result.drop_pct, status))


class FakeDetector:
    def evaluate(self, product: FakeProduct, history: list[int], has_duplicate: bool):
        return type(
            "Result",
            (),
            {"should_publish": True, "drop_pct": 20.2, "reason": "new-low"},
        )()


class FakePublisher:
    def __init__(self) -> None:
        self.sent = []

    def publish(self, product: FakeProduct, result) -> None:
        self.sent.append((product.product_id, result.drop_pct))


def test_run_pipeline_publishes_detected_deal() -> None:
    from pricedrop.app import run_pipeline

    provider = FakeProvider()
    repository = FakeRepository()
    detector = FakeDetector()
    publisher = FakePublisher()

    summary = run_pipeline(
        category="electronics",
        limit=1,
        provider=provider,
        repository=repository,
        detector=detector,
        publisher=publisher,
    )

    assert summary.products_seen == 1
    assert summary.deals_published == 1
    assert len(repository.saved) == 1
    assert publisher.sent == [("naver-1", 20.2)]


def test_load_settings_reads_required_values(monkeypatch) -> None:
    from pricedrop.config import load_settings

    monkeypatch.setenv("NAVER_CLIENT_ID", "naver-id")
    monkeypatch.setenv("NAVER_CLIENT_SECRET", "naver-secret")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "bot-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "chat-id")

    settings = load_settings()

    assert settings.naver_client_id == "naver-id"
    assert settings.telegram_chat_id == "chat-id"


def test_naver_provider_maps_api_items() -> None:
    from pricedrop.providers.naver import NaverProvider

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {
                "items": [
                    {
                        "productId": "1001",
                        "title": "<b>Gaming Mouse</b>",
                        "lprice": "79000",
                        "link": "https://example.com/naver-1",
                        "category1": "디지털/가전",
                    }
                ]
            }

    class FakeSession:
        def __init__(self) -> None:
            self.calls = []

        def get(self, url: str, headers: dict, params: dict, timeout: int):
            self.calls.append((url, headers, params, timeout))
            return FakeResponse()

    provider = NaverProvider("id", "secret", session=FakeSession())

    products = provider.fetch_products(category="electronics", limit=1)

    assert len(products) == 1
    assert products[0].product_id == "1001"
    assert products[0].title == "Gaming Mouse"
    assert products[0].current_price == 79000


def test_telegram_publisher_posts_formatted_message() -> None:
    from pricedrop.models import DetectionResult, Product
    from pricedrop.publishing.telegram import TelegramPublisher

    class FakeSession:
        def __init__(self) -> None:
            self.calls = []

        def post(self, url: str, json: dict, timeout: int):
            self.calls.append((url, json, timeout))
            return type("Response", (), {"raise_for_status": lambda self: None})()

    publisher = TelegramPublisher("bot-token", "chat-id", session=FakeSession())
    product = Product(
        product_id="1001",
        title="Gaming Mouse",
        category="electronics",
        current_price=79000,
        product_url="https://example.com/naver-1",
    )
    result = DetectionResult(should_publish=True, drop_pct=20.2, reason="new-drop")

    publisher.publish(product, result)

    sent_url, payload, timeout = publisher.session.calls[0]
    assert "sendMessage" in sent_url
    assert payload["chat_id"] == "chat-id"
    assert "Gaming Mouse" in payload["text"]
    assert "20.2%" in payload["text"]
    assert timeout == 10


def test_run_pipeline_records_duplicate_skip_with_real_repository() -> None:
    from pricedrop.app import run_pipeline
    from pricedrop.db.repository import SQLiteRepository
    from pricedrop.db.schema import create_schema
    from pricedrop.detection.engine import DropDetector
    from pricedrop.models import Product

    class SingleProductProvider:
        def __init__(self, product) -> None:
            self.product = product

        def fetch_products(self, category: str, limit: int):
            return [self.product]

    class MemoryPublisher:
        def __init__(self) -> None:
            self.sent = []

        def publish(self, product, result) -> None:
            self.sent.append((product.product_id, result.reason))

    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    repository = SQLiteRepository(conn)
    detector = DropDetector()
    publisher = MemoryPublisher()
    product = Product(
        product_id="1001",
        title="Gaming Mouse",
        category="electronics",
        current_price=79000,
        product_url="https://example.com/naver-1",
    )

    for price in [100000, 101000, 99000, 98000]:
        repository.save_product_snapshot(
            Product(
                product_id=product.product_id,
                title=product.title,
                category=product.category,
                current_price=price,
                product_url=product.product_url,
            )
        )

    provider = SingleProductProvider(product)

    first = run_pipeline("electronics", 1, provider, repository, detector, publisher)
    second = run_pipeline("electronics", 1, provider, repository, detector, publisher)

    statuses = [
        row[0]
        for row in conn.execute("SELECT status FROM detected_deals ORDER BY id ASC").fetchall()
    ]

    assert first.deals_published == 1
    assert second.deals_published == 0
    assert statuses == ["published", "skipped"]


def test_main_parses_arguments_and_delegates(monkeypatch, tmp_path) -> None:
    from pricedrop.app import main
    from pricedrop.models import PipelineSummary

    captured = {}

    def fake_run_with_defaults(category: str, limit: int, db_path: str) -> PipelineSummary:
        captured["category"] = category
        captured["limit"] = limit
        captured["db_path"] = db_path
        return PipelineSummary(products_seen=3, deals_published=1)

    monkeypatch.setattr("pricedrop.app.run_with_defaults", fake_run_with_defaults)

    exit_code = main(
        [
            "--category",
            "electronics",
            "--limit",
            "3",
            "--db-path",
            str(tmp_path / "pricedrop.db"),
        ]
    )

    assert exit_code == 0
    assert captured["category"] == "electronics"
    assert captured["limit"] == 3
