import os
import sys
import asyncio

from aiogram import Bot


async def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    allowed_id = os.getenv("TELEGRAM_ALLOWED_USER_ID", "")
    print("TELEGRAM_BOT_TOKEN:", "sozlangan" if token else "SOZLANMAGAN")
    print("TELEGRAM_ALLOWED_USER_ID:", allowed_id or "SOZLANMAGAN")
    if not token:
        sys.exit(2)

    bot = Bot(token)
    try:
        me = await bot.get_me()
    except Exception as error:
        text = str(error)
        if "Unauthorized" in text or "401" in text:
            print("XATOLIK: bot tokeni bekor qilingan yoki noto'g'ri.")
            print("BotFather ichida /token bilan yangi token oling.")
        else:
            print("XATOLIK:", text)
        sys.exit(3)
    finally:
        await bot.session.close()

    print(f"BOT_OK: @{me.username} ({me.id})")


if __name__ == "__main__":
    asyncio.run(main())
