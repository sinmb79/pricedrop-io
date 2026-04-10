import argparse
import sqlite3

from pricedrop.config import load_settings
from pricedrop.db.repository import SQLiteRepository
from pricedrop.db.schema import create_schema
from pricedrop.detection.engine import DropDetector
from pricedrop.models import PipelineSummary
from pricedrop.providers.naver import NaverProvider
from pricedrop.publishing.telegram import TelegramPublisher


def run_pipeline(category: str, limit: int, provider, repository, detector, publisher) -> PipelineSummary:
    products = provider.fetch_products(category=category, limit=limit)
    summary = PipelineSummary(products_seen=len(products), deals_published=0)

    for product in products:
        history = repository.recent_history(product.product_id, days=30)
        has_duplicate = repository.has_recent_better_deal(product.product_id, product.current_price, days=14)
        result = detector.evaluate(product, history, has_duplicate)
        repository.save_product_snapshot(product)

        if result.should_publish:
            publisher.publish(product, result)
            repository.record_deal(product, result, status="published")
            summary.deals_published += 1
        else:
            repository.record_deal(product, result, status="skipped")

    return summary


def run_with_defaults(category: str, limit: int, db_path: str) -> PipelineSummary:
    settings = load_settings()
    conn = sqlite3.connect(db_path)
    create_schema(conn)

    provider = NaverProvider(settings.naver_client_id, settings.naver_client_secret)
    repository = SQLiteRepository(conn)
    detector = DropDetector()
    publisher = TelegramPublisher(settings.telegram_bot_token, settings.telegram_chat_id)

    return run_pipeline(category, limit, provider, repository, detector, publisher)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the PriceDrop MVP pipeline.")
    parser.add_argument("--category", default="electronics")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--db-path", default="pricedrop.db")
    args = parser.parse_args(argv)

    run_with_defaults(args.category, args.limit, args.db_path)
    return 0
