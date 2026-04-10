from dataclasses import dataclass


@dataclass(slots=True)
class DetectionResult:
    should_publish: bool
    drop_pct: float
    reason: str


class DropDetector:
    def __init__(self, category_thresholds: dict[str, float] | None = None, minimum_history: int = 3) -> None:
        self.category_thresholds = category_thresholds or {"electronics": 20.0}
        self.minimum_history = minimum_history

    def evaluate(self, product, history: list[int], has_duplicate: bool) -> DetectionResult:
        if len(history) < self.minimum_history:
            return DetectionResult(False, 0.0, "insufficient-history")

        if has_duplicate:
            return DetectionResult(False, 0.0, "duplicate-deal")

        baseline = sum(history) / len(history)
        drop_pct = ((baseline - product.current_price) / baseline) * 100

        if self._is_suspicious_inflation(product.current_price, history):
            return DetectionResult(False, round(drop_pct, 2), "suspicious-inflation")

        threshold = self.category_thresholds.get(product.category, 25.0)
        if drop_pct < threshold:
            return DetectionResult(False, round(drop_pct, 2), "below-threshold")

        return DetectionResult(True, round(drop_pct, 2), "new-drop")

    def _is_suspicious_inflation(self, current_price: int, history: list[int]) -> bool:
        historic_floor = min(history)
        historic_peak = max(history)
        return historic_peak >= historic_floor * 1.15 and current_price <= historic_floor * 1.02
