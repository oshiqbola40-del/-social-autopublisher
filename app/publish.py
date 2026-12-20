import os
import time
from pathlib import Path

import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


YOUTUBE_SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def publish_youtube(
    video_path: Path,
    title: str,
    description: str,
    client_secrets_file: str,
    token_file: str,
) -> str:
    if not Path(client_secrets_file).exists():
        return "YouTube: credentials/youtube.json topilmadi"
    if not Path(token_file).exists():
        return "YouTube: avval python scripts/youtube_authorize.py buyruqini ishga tushiring"

    credentials = Credentials.from_authorized_user_file(token_file, YOUTUBE_SCOPES)
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        Path(token_file).write_text(credentials.to_json())

    youtube = build("youtube", "v3", credentials=credentials)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "categoryId": "28",
            },
            "status": {
                "privacyStatus": "private",
                "selfDeclaredMadeForKids": False,
            },
        },
        media_body=MediaFileUpload(str(video_path), chunksize=-1, resumable=True),
    )
    response = request.execute()
    video_id = response["id"]
    return f"YouTube: https://youtube.com/watch?v={video_id}"


def publish_instagram(
    video_path: Path,
    caption: str,
    access_token: str,
    instagram_user_id: str,
    video_base_url: str,
) -> str:
    if not access_token or not instagram_user_id:
        return "Instagram: token yoki account ID sozlanmagan"
    if not video_base_url:
        return "Instagram: INSTAGRAM_VIDEO_BASE_URL sozlanmagan"

    public_url = f"{video_base_url.rstrip('/')}/{video_path.name}"
    base_url = "https://graph.facebook.com/v23.0"

    container_response = requests.post(
        f"{base_url}/{instagram_user_id}/media",
        data={
            "media_type": "REELS",
            "video_url": public_url,
            "caption": caption,
            "access_token": access_token,
        },
        timeout=30,
    )
    container_response.raise_for_status()
    container_id = container_response.json()["id"]

    for _ in range(30):
        status_response = requests.get(
            f"{base_url}/{container_id}",
            params={"fields": "status_code", "access_token": access_token},
            timeout=30,
        )
        status_response.raise_for_status()
        status_code = status_response.json().get("status_code")
        if status_code == "FINISHED":
            break
        if status_code == "ERROR":
            return "Instagram: video qayta ishlashda xato"
        time.sleep(5)
    else:
        return "Instagram: video qayta ishlash uchun vaqt tugadi"

    publish_response = requests.post(
        f"{base_url}/{instagram_user_id}/media_publish",
        data={"creation_id": container_id, "access_token": access_token},
        timeout=30,
    )
    publish_response.raise_for_status()
    media_id = publish_response.json()["id"]
    return f"Instagram: media joylandi (ID: {media_id})"
