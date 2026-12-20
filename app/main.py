import asyncio
import os
import shutil

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from app.config import load_config
from app.content import generate_content, generate_topic
from app.diagnostics import run_diagnostics
from app.video import create_video
from app.publish import publish_instagram, publish_youtube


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
    await message.answer(await run_diagnostics(config, bot))


@dp.message(F.text == "/check")
async def check(message: Message) -> None:
    await status(message)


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
    platform_results = [
        publish_youtube(
            video_path,
            content["title"],
            caption,
            config.youtube_client_secrets_file,
            config.youtube_token_file,
        ),
        publish_instagram(
            video_path,
            caption,
            config.instagram_access_token,
            config.instagram_business_account_id,
            config.instagram_video_base_url,
        ),
    ]
    await message.answer(
        "Joylash natijasi:\n" + "\n".join(platform_results)
    )
    for stale_file in config.output_dir.glob(f"{video_path.stem}.*"):
        if stale_file != video_path and stale_file.suffix in {".png", ".mp3"}:
            stale_file.unlink(missing_ok=True)


@dp.message(F.text == "/auto")
async def auto_post(message: Message) -> None:
    if not is_allowed(message):
        await message.answer("Bu bot faqat ruxsat berilgan foydalanuvchi uchun.")
        return
    await message.answer(
        "Avtomatik mavzu uchun mavzular:\n"
        "- Yangiliklar\n"
        "- Texnologiya\n"
        "- Multfilm\n\n"
        f"Jadval: {config.auto_post_interval_hours} soatda bir marta\n"
        f"Holat: {'yoqilgan' if config.auto_post_enabled else 'o‘chirilgan'}"
    )


async def scheduled_post() -> None:
    if not config.auto_post_enabled:
        return
    if not config.telegram_allowed_user_id:
        return

    while True:
        await asyncio.sleep(config.auto_post_interval_hours * 3600)
        topic = generate_topic()
        content = generate_content(topic)
        video_path = await create_video(
            content["title"], content["script"], config.output_dir
        )
        caption = content["caption"] + "\n\n#" + " #".join(content["hashtags"])
        await bot.send_video(
            chat_id=config.telegram_allowed_user_id,
            video=video_path.read_bytes(),
            caption=f"{content['title']}\n\n{caption}",
        )
        await bot.send_message(
            chat_id=config.telegram_allowed_user_id,
            text="Joylash natijasi:\n"
            + publish_youtube(
                video_path,
                content["title"],
                caption,
                config.youtube_client_secrets_file,
                config.youtube_token_file,
            )
            + "\n"
            + publish_instagram(
                video_path,
                caption,
                config.instagram_access_token,
                config.instagram_business_account_id,
                config.instagram_video_base_url,
            ),
        )


async def main() -> None:
    if not config.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN sozlanmagan")

    try:
        bot_identity = await bot.get_me()
    except Exception as error:
        text = str(error)
        if "Unauthorized" in text or "401" in text:
            raise RuntimeError(
                "Telegram bot tokeni bekor qilingan yoki noto'g'ri. "
                "BotFather ichida /token bilan yangi token oling."
            ) from error
        raise RuntimeError(f"Telegram APIga ulanib bo'lmadi: {text}") from error

    print(f"Telegram bot ulandi: @{bot_identity.username}")

    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg o'rnatilmagan: apt-get install -y ffmpeg")

    if config.auto_post_enabled:
        asyncio.create_task(scheduled_post())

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
