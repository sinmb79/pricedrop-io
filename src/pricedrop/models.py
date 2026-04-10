from dataclasses import dataclass


@dataclass(slots=True)
class PipelineSummary:
    products_seen: int = 0
    deals_published: int = 0


@dataclass(slots=True)
class Product:
    product_id: str
    title: str
    category: str
    current_price: int
    product_url: str


@dataclass(slots=True)
class DetectionResult:
    should_publish: bool
    drop_pct: float
    reason: str
