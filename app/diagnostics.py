import asyncio
import os
import shutil
from pathlib import Path

import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.config import Config


def _check_youtube(config: Config) -> str:
    client_file = Path(config.youtube_client_secrets_file)
    token_file = Path(config.youtube_token_file)
    if not client_file.is_file():
        return "YouTube: Google OAuth client fayli yo'q"
    if not token_file.is_file():
        return "YouTube: OAuth ruxsati olinmagan"
    try:
        credentials = Credentials.from_authorized_user_file(
            str(token_file), ["https://www.googleapis.com/auth/youtube.upload"]
        )
        if credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            token_file.write_text(credentials.to_json())
        if not credentials.valid:
            return "YouTube: OAuth token yaroqsiz yoki muddati tugagan"
        youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
        result = youtube.channels().list(part="id", mine=True).execute()
        if not result.get("items"):
            return "YouTube: ruxsat bor, lekin kanal aniqlanmadi"
        return "YouTube: ulandi"
    except Exception:
        return "YouTube: ulanish tekshiruvi xato berdi; OAuth sozlamasini tekshiring"


def _check_instagram(config: Config) -> list[str]:
    if not config.instagram_access_token or not config.instagram_business_account_id:
        return ["Instagram: access token yoki professional account ID yetishmaydi"]

    checks = []
    try:
        response = requests.get(
            f"https://graph.facebook.com/v23.0/{config.instagram_business_account_id}",
            params={
                "fields": "id,username,account_type",
                "access_token": config.instagram_access_token,
            },
            timeout=15,
        )
        response.raise_for_status()
        account = response.json()
        checks.append(
            f"Instagram: ulandi (@{account.get('username', 'hisob')})"
        )
    except requests.RequestException:
        checks.append("Instagram: Graph API tekshiruvi muvaffaqiyatsiz")

    if not config.instagram_video_base_url:
        checks.append("Instagram video hosting: public URL sozlanmagan")
        return checks

    video_files = sorted(
        config.output_dir.glob("*.mp4"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    ) if config.output_dir.is_dir() else []
    if not video_files:
        checks.append("Instagram video hosting: test videosi hali yaratilmagan")
        return checks

    public_video_url = (
        f"{config.instagram_video_base_url.rstrip('/')}/{video_files[0].name}"
    )
    try:
        response = requests.head(public_video_url, allow_redirects=True, timeout=15)
        if response.status_code == 405:
            response = requests.get(
                public_video_url,
                headers={"Range": "bytes=0-0"},
                allow_redirects=True,
                timeout=15,
                stream=True,
            )
        if response.ok:
            checks.append("Instagram video hosting: oxirgi video public URL orqali ochildi")
        else:
            checks.append(
                f"Instagram video hosting: oxirgi video ochilmadi (HTTP {response.status_code})"
            )
    except requests.RequestException:
        checks.append("Instagram video hosting: public URLga ulanib bo'lmadi")
    return checks


async def run_diagnostics(config: Config, bot) -> str:
    lines = []

    if config.telegram_bot_token:
        try:
            identity = await bot.get_me()
            lines.append(f"Telegram: ulandi (@{identity.username or identity.id})")
        except Exception:
            lines.append("Telegram: bot tokeni yoki Telegram API ulanishi xato")
    else:
        lines.append("Telegram: TELEGRAM_BOT_TOKEN sozlanmagan")

    if not config.telegram_allowed_user_id:
        lines.append("Ruxsat nazorati: ID sozlanmagan — bot buyruqlari hammaga ochiq")
    else:
        lines.append("Ruxsat nazorati: foydalanuvchi ID cheklovi sozlangan")

    ffmpeg = shutil.which("ffmpeg")
    lines.append(f"FFmpeg: {ffmpeg or 'topilmadi'}")

    try:
        config.output_dir.mkdir(parents=True, exist_ok=True)
        writable = os.access(config.output_dir, os.W_OK)
        lines.append(
            "Video papkasi: yozish mumkin" if writable
            else "Video papkasi: yozish ruxsati yo'q"
        )
    except OSError:
        lines.append("Video papkasi: yaratib yoki tekshirib bo'lmadi")

    if config.openai_api_key:
        def check_openai() -> bool:
            response = requests.get(
                "https://api.openai.com/v1/models",
                headers={"Authorization": f"Bearer {config.openai_api_key}"},
                timeout=15,
            )
            response.raise_for_status()
            return True

        try:
            await asyncio.to_thread(check_openai)
            lines.append("OpenAI: API key tekshirildi")
        except requests.RequestException:
            lines.append("OpenAI: API key yoki API ulanishi xato")
    else:
        lines.append("OpenAI: kalit yo'q — demo matn ishlatiladi")

    lines.append(await asyncio.to_thread(_check_youtube, config))
    lines.extend(await asyncio.to_thread(_check_instagram, config))
    lines.append(
        "Avtomatik jadval: "
        + (
            f"yoqilgan, har {config.auto_post_interval_hours} soatda"
            if config.auto_post_enabled
            else "o'chirilgan"
        )
    )
    return "Tizim tekshiruvi:\n" + "\n".join(f"• {line}" for line in lines)
