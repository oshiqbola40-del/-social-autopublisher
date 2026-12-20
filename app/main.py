import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from app.config import load_config
from app.content import generate_content
from app.publish import publish_instagram, publish_youtube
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
        "Salom! /create mavzu buyrug'i bilan video yarating.\n"
        "Masalan: /create Sun'iy intellektning so'nggi yangiliklari"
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
    await message.answer(
        "Tayyor.\n"
        f"{publish_youtube(video_path, content['title'], caption)}\n"
        f"{publish_instagram(video_path, caption)}"
    )


async def main() -> None:
    if not config.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN sozlanmagan")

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
