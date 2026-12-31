@echo off
chcp 65001 >nul
title Hamel Video Downloader
cd /d "%~dp0"

set PY=
where python >nul 2>nul
if not errorlevel 1 set PY=python
if not defined PY (
  where py >nul 2>nul
  if not errorlevel 1 set PY=py
)
if not defined PY (
  echo.
  echo [!] Python machi mrkkez 3la jhazek!
  echo     7emmel men: https://www.python.org/downloads/
  echo     WAjD BAj: f awel page dyal ten9eb, 3ellem 3la "Add Python to PATH"
  echo.
  pause
  exit /b 1
)

echo [*] kanseb / kan-ajed yt-dlp... (awel marra kaykhoud chwiya)
%PY% -m pip install --upgrade yt-dlp
if errorlevel 1 (
  echo.
  echo [!] makanch t9der nseb yt-dlp - 7ell internet w 3awed
  echo.
  pause
  exit /b 1
)

echo [*] kat-bda l-app... hada l-navigateur ghadi y7ell wa7do
%PY% app.py
pause
