#!/usr/bin/env bash
# حَمِّل أي فيديو — تشغيل ف ماك / لينكس
cd "$(dirname "$0")" || exit 1

if ! command -v python3 >/dev/null 2>&1; then
  echo "[!] rkkb python3 men: https://www.python.org/downloads/"
  exit 1
fi

echo "[*] kanseb / kan-ajed yt-dlp..."
python3 -m pip install --upgrade yt-dlp 2>/dev/null || python3 -m pip install --user --upgrade yt-dlp

echo "[*] kat-bda l-app..."
python3 app.py
