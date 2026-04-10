import re

import requests

from pricedrop.models import Product


class NaverProvider:
    def __init__(self, client_id: str, client_secret: str, session=None) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self.session = session or requests.Session()

    def fetch_products(self, category: str, limit: int) -> list[Product]:
        response = self.session.get(
            "https://openapi.naver.com/v1/search/shop.json",
            headers={
                "X-Naver-Client-Id": self.client_id,
                "X-Naver-Client-Secret": self.client_secret,
            },
            params={"query": category, "display": limit, "sort": "sim"},
            timeout=10,
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        return [self._to_product(item, category) for item in items]

    def _to_product(self, item: dict, category: str) -> Product:
        title = re.sub(r"<[^>]+>", "", item.get("title", "")).strip()
        return Product(
            product_id=str(item.get("productId", "")),
            title=title,
            category=category,
            current_price=int(item.get("lprice", 0)),
            product_url=item.get("link", ""),
        )
