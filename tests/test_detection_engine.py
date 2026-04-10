from dataclasses import dataclass


@dataclass
class Product:
    product_id: str
    title: str
    category: str
    current_price: int
    product_url: str


def test_detector_requires_enough_history() -> None:
    from pricedrop.detection.engine import DropDetector

    detector = DropDetector()
    product = Product("naver-1", "Mouse", "electronics", 79000, "https://example.com")

    result = detector.evaluate(product, history=[82000, 81000], has_duplicate=False)

    assert result.should_publish is False
    assert result.reason == "insufficient-history"


def test_detector_publishes_when_drop_exceeds_threshold() -> None:
    from pricedrop.detection.engine import DropDetector

    detector = DropDetector()
    product = Product("naver-1", "Mouse", "electronics", 79000, "https://example.com")

    result = detector.evaluate(
        product,
        history=[100000, 101000, 99000, 98000, 97000],
        has_duplicate=False,
    )

    assert result.should_publish is True
    assert round(result.drop_pct, 1) == 20.2
    assert result.reason == "new-drop"


def test_detector_blocks_suspicious_price_inflation() -> None:
    from pricedrop.detection.engine import DropDetector

    detector = DropDetector()
    product = Product("naver-1", "Mouse", "electronics", 79000, "https://example.com")

    result = detector.evaluate(
        product,
        history=[80000, 81000, 115000, 118000, 117000],
        has_duplicate=False,
    )

    assert result.should_publish is False
    assert result.reason == "suspicious-inflation"


def test_detector_blocks_recent_duplicate_deal() -> None:
    from pricedrop.detection.engine import DropDetector

    detector = DropDetector()
    product = Product("naver-1", "Mouse", "electronics", 79000, "https://example.com")

    result = detector.evaluate(
        product,
        history=[100000, 101000, 99000, 98000, 97000],
        has_duplicate=True,
    )

    assert result.should_publish is False
    assert result.reason == "duplicate-deal"
