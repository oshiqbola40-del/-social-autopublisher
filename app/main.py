import asyncio
import os
import shutil

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from app.config import load_config
from app.content import generate_content
from app.video import create_video


config = load_config()
bot = Bot(config.telegram_bot_token)
dp = Dispatcher()


def is_allowed(message: Message) -> bool:
    return (
        config.telegram_allowed_user_id == 0
        or message.from_user is not None
        and message.from_user.id == config.telegram_allowed_user_id
    )


@dp.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer(
        "Salom! Mavzu yuboring:\n"
        "/create Sun'iy intellektning so'nggi yangiliklari\n"
        "/status — bot holati"
    )


@dp.message(F.text == "/status")
async def status(message: Message) -> None:
    if not is_allowed(message):
        await message.answer("Bu bot faqat ruxsat berilgan foydalanuvchi uchun.")
        return
    ffmpeg_ready = shutil.which("ffmpeg") is not None
    ai_ready = bool(config.openai_api_key)
    await message.answer(
        "Bot holati:\n"
        "- FFmpeg: " + ("tayyor" if ffmpeg_ready else "o'rnatilmagan") + "\n"
        f"- AI skript: {'tayyor' if ai_ready else 'demo rejim'}\n"
        "- Telegram video: tayyor"
    )


@dp.message(F.text.startswith("/create"))
async def create(message: Message) -> None:
    if not is_allowed(message):
        await message.answer("Bu bot faqat ruxsat berilgan foydalanuvchi uchun.")
        return

    topic = message.text.replace("/create", "", 1).strip()
    if not topic:
        await message.answer("Mavzuni yozing: /create Texnologiya yangiliklari")
        return

    await message.answer("Kontent va video tayyorlanmoqda...")
    content = generate_content(topic)
    video_path = await create_video(
        content["title"], content["script"], config.output_dir
    )

    caption = content["caption"] + "\n\n#" + " #".join(content["hashtags"])
    await message.answer_video(
        video=video_path.read_bytes(),
        caption=f"{content['title']}\n\n{caption}",
        supports_streaming=True,
    )
    await message.answer("Videoni Telegramdan oldingiz. YouTube/Instagram joylash hali ulanmagan.")
    for stale_file in config.output_dir.glob(f"{video_path.stem}.*"):
        if stale_file != video_path and stale_file.suffix in {".png", ".mp3"}:
            stale_file.unlink(missing_ok=True)


async def main() -> None:
    if not config.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN sozlanmagan")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg o'rnatilmagan: apt-get install -y ffmpeg")

    webhook_url = os.getenv("WEBHOOK_URL", "").rstrip("/")
    port = int(os.getenv("PORT", "8080"))
    if webhook_url:
        app = web.Application()
        setup_application(app, dp, bot=bot)
        SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path="/telegram")
        await bot.set_webhook(f"{webhook_url}/telegram")
        web.run_app(app, host="0.0.0.0", port=port)
    else:
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
