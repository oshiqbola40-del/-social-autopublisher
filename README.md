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

## Codespaces tezkor sozlash

```bash
bash setup-codespace.sh
nano .env
.venv/bin/python -m app.main
```

Avtomatik mavzu uchun `.env`:

```text
AUTO_POST_ENABLED=true
AUTO_POST_INTERVAL_HOURS=6
```

Bot Telegramda `/auto` bilan avtomatik jadval holatini ko‘rsatadi.

## 4. Render bepul deploy

1. GitHub reponing `-social-autopublisher` sahifasida **Blueprint** yoki **Deploy** menyusini oching.
2. Render.com’da yangi **Blueprint** tanlab, ushbu reponi ulang.
3. Environment maydonlariga `TELEGRAM_BOT_TOKEN` va `TELEGRAM_ALLOWED_USER_ID`ni kiriting.
4. Render service uchun berilgan HTTPS manzilni `WEBHOOK_URL` sifatida kiriting:

```text
https://social-autopublisher.onrender.com
```

Deploy tugagach, bot `/create` buyrug‘ini qabul qiladi. Bepul Render serveri ancha vaqt ishlatilmasa, uyqu rejimiga kirishi mumkin; Telegramdan birinchi buyruq olgach, u qayta uyg‘onishi uchun bir necha soniya ketishi mumkin.
