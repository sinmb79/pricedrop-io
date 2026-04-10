import requests


class TelegramPublisher:
    def __init__(self, bot_token: str, chat_id: str, session=None) -> None:
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.session = session or requests.Session()

    def publish(self, product, result) -> None:
        response = self.session.post(
            f"https://api.telegram.org/bot{self.bot_token}/sendMessage",
            json={
                "chat_id": self.chat_id,
                "text": self._format_message(product, result),
                "disable_web_page_preview": False,
            },
            timeout=10,
        )
        response.raise_for_status()

    def _format_message(self, product, result) -> str:
        return (
            f"[PriceDrop] {product.title}\n"
            f"Price: {product.current_price:,} KRW\n"
            f"Drop: {result.drop_pct:.1f}%\n"
            f"Reason: {result.reason}\n"
            f"Link: {product.product_url}"
        )
