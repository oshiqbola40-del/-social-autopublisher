import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    telegram_bot_token: str
    telegram_allowed_user_id: int
    openai_api_key: str
    openai_model: str
    youtube_client_secrets_file: str
    instagram_access_token: str
    instagram_business_account_id: str
    instagram_video_base_url: str
    youtube_token_file: str
    auto_post_enabled: bool
    auto_post_interval_hours: int
    output_dir: Path


def load_config() -> Config:
    return Config(
        telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
        telegram_allowed_user_id=int(os.getenv("TELEGRAM_ALLOWED_USER_ID", "0")),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        youtube_client_secrets_file=os.getenv(
            "YOUTUBE_CLIENT_SECRETS_FILE", "credentials/youtube.json"
        ),
        instagram_access_token=os.getenv("INSTAGRAM_ACCESS_TOKEN", ""),
        instagram_business_account_id=os.getenv(
            "INSTAGRAM_BUSINESS_ACCOUNT_ID", ""
        ),
        instagram_video_base_url=os.getenv("INSTAGRAM_VIDEO_BASE_URL", ""),
        youtube_token_file=os.getenv(
            "YOUTUBE_TOKEN_FILE", "credentials/youtube-token.json"
        ),
        auto_post_enabled=os.getenv("AUTO_POST_ENABLED", "false").lower() == "true",
        auto_post_interval_hours=int(
            os.getenv("AUTO_POST_INTERVAL_HOURS", "6")
        ),
        output_dir=Path(os.getenv("OUTPUT_DIR", "output")),
    )
