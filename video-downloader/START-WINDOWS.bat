@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Hamel Video Downloader
cd /d "%~dp0"

echo ============================================================
echo    HAMEL VIDEO DOWNLOADER - Setup otomatique
echo    kanverifi Python, kanseb yt-dlp, o kanchghel l-app
echo ============================================================
echo.

set "PY="

rem --- 1) python 3 deja kayn f PATH?
python -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=python"

rem --- 2) py launcher
if not defined PY (
  py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=py"
)

rem --- 3) python mrekkez walakin machi f PATH
if not defined PY (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do (
    if exist "%%D\python.exe" "%%D\python.exe" -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=%%D\python.exe"
  )
  for /d %%D in ("%ProgramFiles%\Python\Python*") do (
    if exist "%%D\python.exe" "%%D\python.exe" -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=%%D\python.exe"
  )
)

rem --- 4) ma kayn walou? nseb python otomatiquement
if not defined PY (
  echo [!] Python ma kanch 3la jhazek.
  echo [*] ghadi nsebo WA7DI... tsenna 1-2 d9ay9, ma tseddch had l-fenetre.
  echo.
  where winget >nul 2>nul && (
    winget install -e --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements --disable-interactivity
  ) || (
    echo [*] kanjib Python installer men python.org...
    curl -L --retry 3 -o python-setup.exe "https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe" || powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe' -OutFile 'python-setup.exe'"
    if exist python-setup.exe python-setup.exe /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
  )
  rem --- n3awed n9elleb 3la python men ba3d ten9eb
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do (
    if exist "%%D\python.exe" "%%D\python.exe" -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=%%D\python.exe"
  )
  for /d %%D in ("%ProgramFiles%\Python\Python*") do (
    if exist "%%D\python.exe" "%%D\python.exe" -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=%%D\python.exe"
  )
  if not defined PY (
    where python >nul 2>nul && set "PY=python"
    where py >nul 2>nul && set "PY=py"
  )
)

if not defined PY (
  echo.
  echo [!] ma 9dertch nseb Python otomatiquement.
  echo     Rkkbo yeddiya men: https://www.python.org/downloads/
  echo     WAjD BAj: 3ellem 3la "Add Python to PATH" f awel page.
  echo     Men ba3d 3awed double-clic 3la had l-fichier.
  echo.
  pause
  exit /b 1
)

echo.
echo [*] Python l9ito: %PY%
echo [*] kanseb / kan-ajed yt-dlp... awel marra kaykhoud chwiya
"%PY%" -m pip install --upgrade yt-dlp
if errorlevel 1 (
  echo [!] yt-dlp ma tsebch - 7ell internet o 3awed double-clic
  pause
  exit /b 1
)

echo.
echo [*] kat-bda l-app... l-navigateur ghadi y7ell wa7do
echo     Bach tsali: sedd had l-fenetre
echo.
"%PY%" app.py
pause
