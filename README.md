# Telegram social content bot

O'zbekcha ssenariy, ovozli vertikal video va Telegram preview yaratadigan MVP.

## 1. O'rnatish

```bash
cd /root/social-autopublisher
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
sudo apt-get update && sudo apt-get install -y ffmpeg
cp .env.example .env
```

`.env` ichiga `TELEGRAM_BOT_TOKEN` va `TELEGRAM_ALLOWED_USER_ID` qiymatlarini yozing.
Sizning Telegram ID ni `@userinfobot`dan olishingiz mumkin.

## 2. Ishga tushirish

```bash
set -a
. .env
set +a
python -m app.main
```

Telegramda:

```text
/create Sun'iy intellektning bugungi eng muhim yangiliklari
```

## 3. Xususiyatlar

- Rasmiy OpenAI API kaliti berilsa, boshqariladigan AI ssenariy.
- Kalit berilmasa, xavfsiz demo kontent.
- FFmpeg bilan 1080x1920 vertikal video.
- YouTube va Instagram joylash funksiyalarini rasmiy OAuth kalitlari bilan faollashtirish kerak.
- Yangiliklarni avtomatik joylashdan oldin manba va to'g'riligini tekshirish tavsiya qilinadi.
