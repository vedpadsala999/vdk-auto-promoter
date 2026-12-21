@echo off
title VDK Devlopers - Push to GitHub
cd /d "%~dp0"
echo.
echo === VDK Auto Promoter: 1-Click GitHub Push ===
echo Repo: https://github.com/vedpadsala999/vdk-auto-promoter.git
echo.
echo [1/2] GitHub login check / browser popup khulega...
echo       (Agar popup na dikhe to taskbar check karo)
echo.
git -c credential.helper=manager -c credential.interactive=always push -u origin main
if errorlevel 1 (
  echo.
  echo [!] Push fail hua. Ab GitHub login directly try karte hain...
  git credential-manager github login
  echo.
  echo Dobara push try kar rahe hain...
  git -c credential.helper=manager push -u origin main
  if errorlevel 1 (
    echo.
    echo [X] Abhi bhi push fail hua. Upar wala error screenshot bhej do.
    pause
    exit /b 1
  )
)
echo.
echo [2/2] Done! Saari files GitHub par upload ho gayi hain.
echo Ab bas ye 1 click karo:
echo   1. Kholo: https://github.com/vedpadsala999/vdk-auto-promoter/settings/pages
echo   2. Source me "GitHub Actions" select karo.
echo.
echo Live Website: https://vedpadsala999.github.io/vdk-auto-promoter/
echo Live RSS Feed: https://vedpadsala999.github.io/vdk-auto-promoter/feed.xml
echo.
pause
