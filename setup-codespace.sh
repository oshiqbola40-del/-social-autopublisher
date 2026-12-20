#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y ffmpeg
python -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
test -f .env || cp .env.example .env

echo "Setup complete"
echo "Telegram bot tokenini .env ichiga kiriting:"
echo "  nano .env"
