from dataclasses import dataclass
import os


@dataclass(slots=True)
class Settings:
    naver_client_id: str
    naver_client_secret: str
    telegram_bot_token: str
    telegram_chat_id: str


def load_settings() -> Settings:
    return Settings(
        naver_client_id=_require("NAVER_CLIENT_ID"),
        naver_client_secret=_require("NAVER_CLIENT_SECRET"),
        telegram_bot_token=_require("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=_require("TELEGRAM_CHAT_ID"),
    )


def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value
